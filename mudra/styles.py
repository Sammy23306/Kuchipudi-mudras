"""Visual theme: warm temple palette (maroon, saffron, gold on cream) and shared HTML snippets."""
import html

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Poppins:wght@300;400;500;600&display=swap');

:root {
  --maroon: #5b0e2d; --crimson: #9e1b32; --saffron: #f2a33a; --gold: #d4a017;
  --cream: #fff7ec; --paper: #fffdf8; --ink: #2a1a12; --muted: #7a5c4a;
  --pass: #2e7d4f; --fail: #b3261e;
}
html, body, [class*="css"], .stMarkdown, p, li, label, button { font-family: 'Poppins', sans-serif; }
.stApp {
  background-color: var(--cream);
  background-image:
    radial-gradient(circle at 0% 0%, rgba(242,163,58,.18) 0, transparent 35%),
    radial-gradient(circle at 100% 100%, rgba(158,27,50,.12) 0, transparent 40%),
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='80' viewBox='0 0 80 80'%3E%3Cg fill='none' stroke='%23d4a017' stroke-opacity='.13'%3E%3Ccircle cx='40' cy='40' r='14'/%3E%3Cpath d='M40 18c6 8 6 36 0 44M18 40c8-6 36-6 44 0'/%3E%3C/g%3E%3C/svg%3E");
  color: var(--ink);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { padding-top: 1.6rem; max-width: 1150px; }
h1, h2, h3 { font-family: 'Cormorant Garamond', serif !important; color: var(--maroon) !important; }

/* Buttons */
.stButton > button, .stDownloadButton > button {
  border-radius: 999px; border: 1px solid rgba(158,27,50,.25); background: var(--paper);
  color: var(--maroon); font-weight: 500; padding: .45rem 1.3rem; transition: all .18s ease;
}
.stButton > button:hover { border-color: var(--crimson); color: var(--crimson); transform: translateY(-1px); }
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--saffron), var(--crimson)); color: #fff; border: 0;
  box-shadow: 0 6px 16px rgba(158,27,50,.28);
}
.stButton > button[kind="primary"]:hover { color: #fff; box-shadow: 0 10px 22px rgba(158,27,50,.35); }
.stButton > button:disabled { opacity: .45; }

/* Hero */
.hero {
  position: relative; overflow: hidden; border-radius: 28px; padding: 34px 38px; margin-bottom: 26px;
  background: linear-gradient(120deg, #5b0e2d 0%, #8a1838 55%, #c0532e 100%); color: var(--cream);
  box-shadow: 0 18px 40px rgba(91,14,45,.25);
}
.hero::after {
  content: ""; position: absolute; right: -60px; top: -60px; width: 300px; height: 300px; border-radius: 50%;
  background: repeating-radial-gradient(circle, rgba(242,163,58,.35) 0 2px, transparent 2px 16px);
}
.hero .eyebrow { letter-spacing: .32em; text-transform: uppercase; font-size: 12px; color: var(--saffron); font-weight: 600; }
.hero h1 { color: #fff !important; font-size: 3.1rem; line-height: 1.05; margin: 6px 0 8px; padding: 0; }
.hero p { max-width: 620px; opacity: .9; margin: 0; font-weight: 300; }
.hero .stats { display: flex; gap: 28px; margin-top: 20px; flex-wrap: wrap; position: relative; z-index: 1; }
.hero .stat b { font-family: 'Cormorant Garamond', serif; font-size: 2rem; color: var(--saffron); display: block; line-height: 1; }
.hero .stat span { font-size: 12px; opacity: .8; }

/* Tiles */
.tile {
  background: var(--paper); border-radius: 24px; padding: 26px 24px 18px; min-height: 300px;
  border: 1px solid rgba(212,160,23,.35); box-shadow: 0 10px 26px rgba(91,14,45,.08);
  position: relative; overflow: hidden; transition: transform .2s, box-shadow .2s;
}
.tile:hover { transform: translateY(-4px); box-shadow: 0 16px 34px rgba(91,14,45,.14); }
.tile::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 6px; background: var(--accent); }
.tile .icon {
  width: 62px; height: 62px; border-radius: 18px; display: flex; align-items: center; justify-content: center;
  font-size: 32px; background: var(--accent-soft); margin-bottom: 14px;
}
.tile h3 { margin: 0 0 6px; font-size: 1.75rem; }
.tile p { color: var(--muted); font-size: .92rem; min-height: 66px; }
.progress-label { display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); margin: 14px 0 6px; }
.progress { height: 9px; border-radius: 999px; background: #f3e6d6; overflow: hidden; }
.progress > div { height: 100%; border-radius: 999px; background: var(--accent); transition: width .6s ease; }

/* Section header */
.page-head { display: flex; align-items: center; gap: 14px; margin: 4px 0 10px; }
.page-head .badge {
  width: 52px; height: 52px; border-radius: 16px; display: flex; align-items: center; justify-content: center;
  font-size: 26px; background: linear-gradient(135deg, var(--saffron), var(--crimson)); color: #fff;
}
.page-head h1 { margin: 0; padding: 0; font-size: 2.4rem; }
.page-head p { margin: 0; color: var(--muted); font-size: .9rem; }

/* Mudra card (learn) */
.mudra-card {
  background: var(--paper); border-radius: 24px; padding: 26px 28px; height: 100%;
  border: 1px solid rgba(212,160,23,.35); box-shadow: 0 10px 26px rgba(91,14,45,.08);
}
.mudra-card .num { font-size: 12px; letter-spacing: .25em; text-transform: uppercase; color: var(--saffron); font-weight: 600; }
.mudra-card h2 { font-size: 2.6rem; margin: 2px 0 12px; padding: 0; }
.mudra-card h4 { font-family: 'Poppins', sans-serif; font-size: .78rem; letter-spacing: .18em; text-transform: uppercase; color: var(--crimson); margin: 14px 0 4px; }
.mudra-card p { margin: 0; line-height: 1.65; font-size: .95rem; }
[data-testid="stImage"] img { border-radius: 22px; border: 3px solid var(--gold); box-shadow: 0 12px 28px rgba(91,14,45,.18); }

.dots { display: flex; justify-content: center; gap: 8px; margin: 16px 0 4px; }
.dots span { width: 10px; height: 10px; border-radius: 50%; background: #ead7c0; }
.dots span.on { width: 28px; border-radius: 999px; background: linear-gradient(90deg, var(--saffron), var(--crimson)); }
.dots span.seen { background: #e3b98a; }

/* Flashcard */
.flash-meta { display: flex; justify-content: space-between; color: var(--muted); font-size: .85rem; margin-bottom: 8px; }
.flash-q { font-family: 'Cormorant Garamond', serif; font-size: 1.9rem; color: var(--maroon); margin: 4px 0 14px; }
.answer { border-radius: 16px; padding: 12px 16px; margin-bottom: 10px; font-weight: 500; border: 1px solid #ead7c0; background: var(--paper); }
.answer.correct { background: #e7f4ec; border-color: var(--pass); color: var(--pass); }
.answer.wrong { background: #fbe9e7; border-color: var(--fail); color: var(--fail); }
.feedback { border-radius: 16px; padding: 14px 18px; margin: 6px 0 14px; font-weight: 500; }
.feedback.good { background: linear-gradient(135deg, #e7f4ec, #d3ecdc); color: var(--pass); }
.feedback.bad { background: linear-gradient(135deg, #fbe9e7, #f6d5d1); color: var(--fail); }

/* Score screen */
.scorecard {
  text-align: center; border-radius: 28px; padding: 36px 20px; margin: 10px 0 22px; color: var(--cream);
  background: linear-gradient(135deg, #5b0e2d, #9e1b32 60%, #d2752e);
  box-shadow: 0 18px 40px rgba(91,14,45,.25);
}
.scorecard .big { font-family: 'Cormorant Garamond', serif; font-size: 4.2rem; font-weight: 700; line-height: 1; color: #fff; }
.scorecard .big em { color: var(--saffron); font-style: normal; }
.scorecard .sub { opacity: .9; margin-top: 8px; }
.scorecard .stars { font-size: 2rem; letter-spacing: 6px; margin-top: 10px; }

.pill-row { display: flex; gap: 6px; flex-wrap: wrap; margin: 6px 0 14px; }
.pill-row span {
  min-width: 30px; height: 30px; border-radius: 999px; display: inline-flex; align-items: center; justify-content: center;
  font-size: 12px; font-weight: 600; background: #f3e6d6; color: var(--muted); padding: 0 8px;
}
.pill-row span.pass { background: var(--pass); color: #fff; }
.pill-row span.fail { background: var(--fail); color: #fff; }
.pill-row span.now { background: linear-gradient(135deg, var(--saffron), var(--crimson)); color: #fff; }

.result-row {
  display: flex; align-items: center; gap: 14px; background: var(--paper); border-radius: 16px; padding: 10px 14px;
  border: 1px solid #ead7c0; margin-bottom: 8px;
}
.result-row img { width: 54px; height: 54px; object-fit: cover; border-radius: 12px; }
.result-row .name { flex: 1; font-weight: 500; }
.result-row .tag { font-weight: 600; font-size: .85rem; padding: 4px 12px; border-radius: 999px; }
.result-row .tag.pass { background: #e7f4ec; color: var(--pass); }
.result-row .tag.fail { background: #fbe9e7; color: var(--fail); }
.tips { background: var(--paper); border-left: 5px solid var(--saffron); border-radius: 14px; padding: 16px 20px; margin: 10px 0 18px; }
.tips li { margin-bottom: 4px; }
.ref-name { font-family: 'Cormorant Garamond', serif; font-size: 2.2rem; color: var(--maroon); font-weight: 700; line-height: 1.1; margin: 0 0 8px; }
.small-muted { color: var(--muted); font-size: .88rem; line-height: 1.55; }

@media (max-width: 640px) {
  .hero { padding: 24px 22px; border-radius: 22px; }
  .hero h1 { font-size: 2.3rem; }
  .tile { min-height: 0; }
  .mudra-card h2 { font-size: 2rem; }
  .scorecard .big { font-size: 3rem; }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def esc(text: str) -> str:
    return html.escape(str(text))


def progress_bar(fraction: float, label: str, accent: str) -> str:
    pct = max(0, min(100, round(fraction * 100)))
    return (
        f'<div class="progress-label"><span>{esc(label)}</span><span>{pct}%</span></div>'
        f'<div class="progress" style="--accent:{accent}"><div style="width:{pct}%"></div></div>'
    )


def page_header(icon: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="page-head"><div class="badge">{icon}</div>'
        f'<div><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div></div>',
        unsafe_allow_html=True,
    )
