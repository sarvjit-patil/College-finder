"""
CAP Round College Finder — Premium Streamlit Dashboard
Light / Dark mode  |  All-category student analysis
"""

import io
import re
import os
import time

import pandas as pd
import plotly.express as px
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

from cap_parser import extract_courses_from_pdf, parse_colleges_for_course, CATEGORY_LABELS

# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CAP Round College Finder",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# Session state init
# ─────────────────────────────────────────────────────────────────────────────
for key, default in [
    ("theme", "dark"), ("pdf_bytes", None), ("courses", []),
    ("selected_course", None), ("df", None), ("course_search", ""),
]:
    if key not in st.session_state:
        st.session_state[key] = default

THEME = st.session_state.theme
IS_DARK = THEME == "dark"

# ─────────────────────────────────────────────────────────────────────────────
# CSS — theme variables + base styles
# ─────────────────────────────────────────────────────────────────────────────
DARK_VARS = """
:root {
  --bg:        #09090f;
  --bg2:       #111118;
  --card:      #16161e;
  --glass:     rgba(255,255,255,0.04);
  --border:    rgba(255,255,255,0.08);
  --glow:      rgba(99,102,241,0.35);
  --txt:       #f0f0ff;
  --txt2:      #9090b8;
  --txt3:      #5a5a80;
  --shadow:    0 4px 24px rgba(0,0,0,0.5);
  --inp-bg:    #1a1a28;
  --hero-grad: linear-gradient(135deg,#ffffff 0%,#c7d2fe 50%,#a5b4fc 100%);
  --hero-sub:  #9090b8;
  --clr-info:       #c7d2fe;
  --bg-info:        rgba(99,102,241,.08);
  --clr-badge:      #a5b4fc;
  --bg-badge:       rgba(99,102,241,.15);
  --border-badge:   rgba(99,102,241,.28);
  --clr-tag-g:      #93c5fd;
  --bg-tag-g:       rgba(59,130,246,.15);
  --clr-tag-p:      #c4b5fd;
  --bg-tag-p:       rgba(168,85,247,.15);
  --caption-color:  #9090b8;
  --label-color:    #9090b8;
  --expander-color: #f0f0ff;
  --select-txt:     #f0f0ff;
  --select-bg:      #1a1a28;
  --select-hover:   #222230;
}
"""

LIGHT_VARS = """
:root {
  --bg:        #f3f4ff;
  --bg2:       #e8eaf6;
  --card:      #ffffff;
  --glass:     rgba(255,255,255,0.85);
  --border:    rgba(99,102,241,0.18);
  --glow:      rgba(99,102,241,0.40);
  --txt:       #1a1b2e;
  --txt2:      #4a4c6a;
  --txt3:      #7070a0;
  --shadow:    0 4px 16px rgba(99,102,241,0.12);
  --inp-bg:    #ffffff;
  --hero-grad: linear-gradient(135deg,#1e1b4b 0%,#4338ca 50%,#6d28d9 100%);
  --hero-sub:  #4a4c6a;
  --clr-info:       #312e81;
  --bg-info:        rgba(99,102,241,.07);
  --clr-badge:      #4338ca;
  --bg-badge:       rgba(99,102,241,.10);
  --border-badge:   rgba(99,102,241,.30);
  --clr-tag-g:      #1e40af;
  --bg-tag-g:       rgba(59,130,246,.10);
  --clr-tag-p:      #6d28d9;
  --bg-tag-p:       rgba(168,85,247,.10);
  --caption-color:  #4a4c6a;
  --label-color:    #4a4c6a;
  --expander-color: #1a1b2e;
  --select-txt:     #1a1b2e;
  --select-bg:      #ffffff;
  --select-hover:   #e8eaf6;
}"""

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800;900&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,400&display=swap');

/* ── Accent palette (same in both themes) ── */
:root {
  --a1: #6366f1; --a2: #8b5cf6; --a3: #06b6d4;
  --green: #10b981; --yellow: #f59e0b; --red: #ef4444;
  --r: 16px; --rs: 10px;
  --grad: linear-gradient(135deg, var(--a1), var(--a2));
}

/* ── Base ── */
html, body, [class*="css"] {
  font-family: 'DM Sans', 'Poppins', sans-serif !important;
  font-size: 15px !important;
  background: var(--bg) !important;
  color: var(--txt) !important;
}
.stApp { background: var(--bg) !important; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 2.5rem !important; max-width: 1400px; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width:6px; height:6px; }
::-webkit-scrollbar-track { background: var(--bg2); }
::-webkit-scrollbar-thumb { background: var(--a1); border-radius:3px; }

/* ── File uploader ── */
[data-testid="stFileUploader"] {
  background: var(--glass) !important;
  border: 2px dashed var(--glow) !important;
  border-radius: var(--r) !important;
  padding: 2rem !important;
  transition: border-color .3s !important;
}
[data-testid="stFileUploader"]:hover { border-color: var(--a1) !important; }
[data-testid="stFileUploader"] label { color: var(--txt2) !important; }

/* ── Primary button ── */
.stButton > button {
  background: var(--grad) !important;
  color: #fff !important;
  border: none !important;
  border-radius: var(--rs) !important;
  padding: .6rem 1.5rem !important;
  font-size: 1rem !important;
  font-weight: 600 !important;
  font-family: 'Poppins', sans-serif !important;
  letter-spacing: .2px !important;
  transition: all .25s ease !important;
  box-shadow: 0 4px 14px rgba(99,102,241,.3) !important;
}
.stButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 24px rgba(99,102,241,.5) !important;
}

/* ── Download button ── */
.stDownloadButton > button {
  background: var(--card) !important;
  color: var(--txt) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--rs) !important;
  font-weight: 500 !important;
  font-size: .95rem !important;
  transition: all .2s !important;
}
.stDownloadButton > button:hover {
  border-color: var(--a1) !important;
  transform: translateY(-1px) !important;
  box-shadow: var(--shadow) !important;
}

/* ── Inputs / Selects ── */
.stSelectbox > div > div,
.stTextInput > div > div > input,
.stNumberInput > div > div > input {
  background: var(--inp-bg) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--rs) !important;
  color: var(--txt) !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: 1rem !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
  background: var(--card) !important;
  border-radius: var(--rs) !important;
  gap: 6px !important;
  padding: 6px !important;
  border: 1px solid var(--border) !important;
  flex-wrap: nowrap !important;
  overflow-x: auto !important;
  margin-bottom: 1.5rem !important;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--txt2) !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
  font-family: 'Poppins', sans-serif !important;
  transition: all .2s !important;
  font-size: 1rem !important;
  padding: .55rem 1.3rem !important;
  white-space: nowrap !important;
  min-width: fit-content !important;
  letter-spacing: .1px !important;
}
.stTabs [aria-selected="true"] {
  background: var(--grad) !important;
  color: #fff !important;
  box-shadow: 0 2px 10px rgba(99,102,241,.35) !important;
}
/* Tab panel spacing */
.stTabs [data-baseweb="tab-panel"] {
  padding-top: 1.5rem !important;
}

/* ── DataFrame ── */
[data-testid="stDataFrame"] {
  background: var(--card) !important;
  border-radius: var(--r) !important;
  border: 1px solid var(--border) !important;
  overflow: hidden !important;
}
/* Force dataframe cell text to follow theme */
[data-testid="stDataFrame"] * { color: var(--txt) !important; }
[data-testid="stDataFrame"] .dvn-header * { color: var(--txt2) !important; }

/* ── Labels ── */
label, .stSelectbox label, .stTextInput label,
.stNumberInput label, .stSlider label {
  color: var(--label-color, var(--txt2)) !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: .95rem !important;
  font-weight: 500 !important;
}

/* ── Caption / small text ── */
[data-testid="stCaptionContainer"] p,
.stCaption, small {
  color: var(--caption-color, var(--txt2)) !important;
  font-size: .85rem !important;
}

/* ── Expander ── */
.stExpander details {
  border: 1px solid var(--border) !important;
  border-radius: var(--rs) !important;
  background: var(--card) !important;
}
.stExpander details summary {
  color: var(--expander-color, var(--txt)) !important;
  font-weight: 600 !important;
  font-family: 'Poppins', sans-serif !important;
  font-size: 1rem !important;
  padding: .75rem 1rem !important;
}
.stExpander details summary:hover { color: var(--a1) !important; }

/* ── Markdown paragraphs ── */
.stMarkdown p, .stMarkdown li, .stMarkdown span {
  color: var(--txt) !important;
}

/* ── Selectbox dropdown (popover) ── */
[data-baseweb="popover"] {
  background: var(--select-bg, var(--card)) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--rs) !important;
}
[data-baseweb="popover"] li,
[data-baseweb="menu"] li,
[role="option"] {
  color: var(--select-txt, var(--txt)) !important;
  background: var(--select-bg, var(--card)) !important;
  font-family: 'DM Sans', sans-serif !important;
}
[role="option"]:hover,
[data-baseweb="option"]:hover {
  background: var(--select-hover, var(--bg2)) !important;
}

/* ── Number input arrows ── */
.stNumberInput button { color: var(--txt2) !important; }

/* ── Slider labels ── */
.stSlider [data-testid="stTickBar"] p { color: var(--txt2) !important; }

/* ── Success / info / warning boxes ── */
[data-testid="stAlert"] p { color: inherit !important; }

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Alert boxes ── */
.stAlert { border-radius: var(--rs) !important; }

/* ══ CUSTOM COMPONENTS ════════════════════════════════════════════════════ */

/* Hero */
.hero {
  text-align: center;
  padding: 2.5rem 1rem 2rem;
  background: radial-gradient(ellipse at 50% 0%,
    rgba(99,102,241,.12) 0%, transparent 70%);
  border-bottom: 1px solid var(--border);
  margin-bottom: 1.8rem;
}
.hero-title {
  font-size: 3rem;
  font-weight: 800;
  font-family: 'Poppins', sans-serif;
  background: var(--hero-grad);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1.2;
  margin-bottom: .6rem;
  letter-spacing: -.5px;
}
.hero-sub {
  color: var(--hero-sub);
  font-size: 1.1rem;
  font-weight: 400;
  font-family: 'DM Sans', sans-serif;
  max-width: 600px;
  margin: 0 auto;
  line-height: 1.7;
}
.step-badge {
  display: inline-block;
  background: var(--grad);
  color: #fff;
  font-size: .72rem;
  font-weight: 700;
  letter-spacing: 1.4px;
  text-transform: uppercase;
  padding: .28rem .9rem;
  border-radius: 20px;
  margin-bottom: .75rem;
  font-family: 'Poppins', sans-serif;
}
.theme-btn-wrap {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-top: 1.2rem;
}

/* KPI grid */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(155px,1fr));
  gap: .9rem;
  margin-bottom: 1.5rem;
}
.kpi {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--r);
  padding: 1.1rem .9rem;
  text-align: center;
  position: relative;
  overflow: hidden;
  transition: border-color .3s, transform .2s, box-shadow .2s;
}
.kpi::before {
  content:'';
  position:absolute; top:0; left:0; right:0; height:3px;
  background: var(--grad);
}
.kpi:hover { border-color: var(--glow); transform:translateY(-3px); box-shadow: var(--shadow); }
.kpi-icon { font-size:1.5rem; margin-bottom:.3rem; }
.kpi-val {
  font-size:1.9rem; font-weight:800; color:var(--txt);
  line-height:1.1; font-family:'Poppins',sans-serif;
}
.kpi-lbl { font-size:.82rem; color:var(--txt2); font-weight:500; margin-top:.3rem; letter-spacing:.2px; }

/* Course cards */
.course-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px,1fr));
  gap: .7rem;
  margin-top: .8rem;
}
.course-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--rs);
  padding: .85rem 1rem;
  display:flex; align-items:center; gap:.6rem;
  transition: all .25s ease;
  cursor: pointer;
}
.course-card:hover, .course-card.sel {
  border-color: var(--a1);
  background: rgba(99,102,241,.08);
  box-shadow: 0 0 18px rgba(99,102,241,.18);
  transform: translateY(-2px);
}
.course-card .ci { font-size:1.3rem; }
.course-card .cn { font-size:.95rem; font-weight:500; color:var(--txt); line-height:1.3; font-family:'DM Sans',sans-serif; }

/* Section header */
.sh { display:flex; align-items:center; gap:.7rem; margin:1.8rem 0 1.1rem; }
.sh-icon {
  width:34px; height:34px;
  background: var(--grad);
  border-radius:8px;
  display:flex; align-items:center; justify-content:center;
  font-size:.95rem;
}
.sh-title { font-size:1.3rem; font-weight:700; color:var(--txt); font-family:'Poppins',sans-serif; }
.sh-sub { font-size:.88rem; color:var(--txt2); margin-top:.1rem; font-family:'DM Sans',sans-serif; }

/* Filter bar */
.fbar {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--r);
  padding: 1.1rem 1.4rem;
  margin-bottom: 1.3rem;
}

/* Tier cards */
.tier-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:.9rem; margin:.8rem 0; }
.tier { border-radius:var(--r); padding:1.3rem 1rem; text-align:center; border:1px solid; }
.t-dream { background:rgba(239,68,68,.08); border-color:rgba(239,68,68,.28); }
.t-target { background:rgba(245,158,11,.08); border-color:rgba(245,158,11,.28); }
.t-safe { background:rgba(16,185,129,.08); border-color:rgba(16,185,129,.28); }
.tier-lbl {
  font-size:.82rem; font-weight:700; letter-spacing:1px;
  text-transform:uppercase; margin-bottom:.4rem; font-family:'Poppins',sans-serif;
}
.t-dream .tier-lbl { color:var(--red); }
.t-target .tier-lbl { color:var(--yellow); }
.t-safe .tier-lbl { color:var(--green); }
.tier-cnt { font-size:2.6rem; font-weight:800; line-height:1.1; font-family:'Poppins',sans-serif; }
.t-dream .tier-cnt { color:var(--red); }
.t-target .tier-cnt { color:var(--yellow); }
.t-safe .tier-cnt { color:var(--green); }
.tier-desc { font-size:.82rem; color:var(--txt2); margin-top:.4rem; line-height:1.5; font-family:'DM Sans',sans-serif; }

/* Category badge */
.cat-badge {
  display:inline-block;
  padding:.22rem .65rem;
  border-radius:20px;
  font-size:.75rem;
  font-weight:600;
  background: var(--bg-badge, rgba(99,102,241,.15));
  color: var(--clr-badge, #a5b4fc);
  border: 1px solid var(--border-badge, rgba(99,102,241,.25));
  margin:.2rem;
  font-family:'DM Sans',sans-serif;
}

/* Info box */
.info-box {
  background: var(--bg-info, rgba(99,102,241,.08));
  border: 1px solid var(--border-badge, rgba(99,102,241,.22));
  border-radius:var(--rs);
  padding:1rem 1.3rem;
  font-size:.95rem;
  color: var(--clr-info, #c7d2fe);
  margin:.8rem 0;
  font-family:'DM Sans',sans-serif;
  line-height:1.6;
}

/* Tag */
.tag-g {
  background: var(--bg-tag-g, rgba(59,130,246,.15));
  color: var(--clr-tag-g, #93c5fd);
  border:1px solid rgba(59,130,246,.3);
  border-radius:20px; padding:.18rem .55rem;
  font-size:.75rem; font-weight:600;
}
.tag-p {
  background: var(--bg-tag-p, rgba(168,85,247,.15));
  color: var(--clr-tag-p, #c4b5fd);
  border:1px solid rgba(168,85,247,.3);
  border-radius:20px; padding:.18rem .55rem;
  font-size:.75rem; font-weight:600;
}
"""

# Inject theme + base CSS
st.markdown(
    f"<style>{DARK_VARS if IS_DARK else LIGHT_VARS}{BASE_CSS}</style>",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────
COURSE_EMOJIS = {
    "computer":"💻","information":"🖥️","electrical":"⚡","mechanical":"⚙️",
    "civil":"🏗️","electronics":"📡","ai":"🤖","artificial":"🤖","data":"📊",
    "chemical":"⚗️","textile":"🧵","automobile":"🚗","production":"🏭",
    "instrumentation":"🎛️","biomedical":"🩺","biotechnology":"🧬",
    "environmental":"🌿","aeronautical":"✈️","mining":"⛏️","food":"🍱",
    "structural":"🏛️","ocean":"🌊","material":"🔩",
}
def course_emoji(name):
    lo = name.lower()
    for k, e in COURSE_EMOJIS.items():
        if k in lo: return e
    return "📘"


def gen_excel(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    out_df = df.drop(columns=["Categories"], errors="ignore")
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        out_df.to_excel(w, index=False, sheet_name="Colleges")
        ws = w.sheets["Colleges"]
        ws.column_dimensions["B"].width = 62
        ws.column_dimensions["C"].width = 14
    return buf.getvalue()


def gen_pdf(df: pd.DataFrame, course: str, label: str) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                            rightMargin=1.5*cm, leftMargin=1.5*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)
    sty = getSampleStyleSheet()
    story = [
        Paragraph(f"CAP Round — {course}", ParagraphStyle(
            "T", parent=sty["Heading1"], fontSize=17,
            textColor=colors.HexColor("#6366f1"), spaceAfter=5)),
        Paragraph(f"Filter: {label}  |  Total: {len(df)} colleges",
                  ParagraphStyle("S", parent=sty["Normal"], fontSize=8.5,
                                 textColor=colors.HexColor("#888"), spaceAfter=12)),
    ]
    heads = ["Rank","College Name","Choice Code","GOPEN %","Type","District","Page"]
    keys  = ["Rank","College Name","Choice Code","GOPEN","College Type","District","PDF Page"]
    data  = [heads]
    for _, r in df.iterrows():
        data.append([
            str(r["Rank"]),
            str(r["College Name"])[:72],
            str(r["Choice Code"]),
            f"{r['GOPEN']:.2f}%" if pd.notna(r["GOPEN"]) else "N/A",
            str(r["College Type"]),
            str(r["District"]),
            str(r["PDF Page"]),
        ])
    cw = [1.2*cm,10.8*cm,2.8*cm,2*cm,2.5*cm,3.2*cm,1.5*cm]
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#6366f1")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,0),8.5),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("ALIGN",(1,1),(1,-1),"LEFT"),
        ("ALIGN",(5,1),(5,-1),"LEFT"),
        ("FONTNAME",(0,1),(-1,-1),"Helvetica"),
        ("FONTSIZE",(0,1),(-1,-1),7.5),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#1a1a2e"),colors.HexColor("#16213e")]),
        ("TEXTCOLOR",(0,1),(-1,-1),colors.HexColor("#e0e0f0")),
        ("GRID",(0,0),(-1,-1),.3,colors.HexColor("#333355")),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4),
    ]))
    story.append(t)
    doc.build(story)
    return buf.getvalue()


# ─────────────────────────────────────────────────────────────────────────────
# Hero + Theme Toggle
# ─────────────────────────────────────────────────────────────────────────────
hero_col, btn_col = st.columns([7, 1])
with hero_col:
    st.markdown("""
    <div class="hero">
      <div class="hero-title">🎓 CAP Round College Finder</div>
      <div class="hero-sub">
        Upload your CAP Round PDF · auto-detect all courses ·
        explore cutoffs · find your perfect college.
      </div>
    </div>
    """, unsafe_allow_html=True)

with btn_col:
    st.markdown('<div class="theme-btn-wrap">', unsafe_allow_html=True)
    btn_label = "☀️ Light" if IS_DARK else "🌙 Dark"
    if st.button(btn_label, key="theme_toggle", help="Toggle light / dark mode"):
        st.session_state.theme = "light" if IS_DARK else "dark"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — Upload
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="step-badge">Step 1 — Upload PDF</div>', unsafe_allow_html=True)

up_col, demo_col = st.columns([3, 1], gap="large")
with up_col:
    uploaded = st.file_uploader(
        "Drop your CAP Round PDF here",
        type=["pdf"], key="pdf_upload", label_visibility="collapsed",
    )
with demo_col:
    if os.path.exists("input.pdf"):
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📄 Use Demo PDF", width="stretch", key="demo_btn"):
            with open("input.pdf","rb") as f:
                st.session_state.pdf_bytes = f.read()
            st.session_state.courses = []
            st.session_state.selected_course = None
            st.session_state.df = None
            st.rerun()

if uploaded:
    nb = uploaded.read()
    if nb != st.session_state.pdf_bytes:
        st.session_state.pdf_bytes = nb
        st.session_state.courses = []
        st.session_state.selected_course = None
        st.session_state.df = None

# Auto-scan courses
if st.session_state.pdf_bytes and not st.session_state.courses:
    with st.spinner("🔍 Scanning PDF for available courses…"):
        t0 = time.time()
        courses = extract_courses_from_pdf(st.session_state.pdf_bytes)
        elapsed = time.time() - t0
    st.session_state.courses = courses
    st.success(f"✅ Found **{len(courses)} unique courses** in {elapsed:.1f}s")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — Course Selection
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.courses:
    st.markdown("---")
    st.markdown('<div class="step-badge">Step 2 — Select a Course</div>', unsafe_allow_html=True)

    sq_col, _ = st.columns([2, 3])
    with sq_col:
        sq = st.text_input("🔍 Search courses…",
                           placeholder="e.g. Electrical, Computer…",
                           key="course_search_input",
                           value=st.session_state.course_search)
        st.session_state.course_search = sq

    fc = [c for c in st.session_state.courses if sq.lower() in c.lower()] if sq else st.session_state.courses

    if fc:
        cards_html = '<div class="course-grid">'
        for c in fc[:60]:
            sel_cls = "sel" if c == st.session_state.selected_course else ""
            cards_html += (
                f'<div class="course-card {sel_cls}">'
                f'<span class="ci">{course_emoji(c)}</span>'
                f'<span class="cn">{c}</span>'
                f'</div>'
            )
        cards_html += "</div>"
        st.markdown(cards_html, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        sel_idx = fc.index(st.session_state.selected_course) if st.session_state.selected_course in fc else 0
        chosen = st.selectbox("Or pick from dropdown:", fc, index=sel_idx, key="course_sel")
        ac, _ = st.columns([2, 4])
        with ac:
            if st.button(f"🚀 Analyze · {chosen[:40]}", width="stretch", key="analyze_btn"):
                st.session_state.selected_course = chosen
                st.session_state.df = None
                st.rerun()
    else:
        st.markdown('<div class="info-box">No courses match your search. Try a different keyword.</div>',
                    unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — Parse + Full Dashboard
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.selected_course and st.session_state.pdf_bytes:
    course = st.session_state.selected_course

    if st.session_state.df is None:
        with st.spinner(f"⚙️ Extracting **{course}** data from PDF…"):
            t0 = time.time()
            df_all = parse_colleges_for_course(st.session_state.pdf_bytes, course)
            elapsed = time.time() - t0
        st.session_state.df = df_all
        if df_all.empty:
            st.error("No colleges found for this course. Please try another.")
            st.stop()
        st.success(f"✅ Extracted **{len(df_all)} colleges** in {elapsed:.1f}s")

    df_all: pd.DataFrame = st.session_state.df.copy()

    st.markdown("---")
    st.markdown(f"""
    <div class="sh">
      <div class="sh-icon">{course_emoji(course)}</div>
      <div>
        <div class="sh-title">{course} — Dashboard</div>
        <div class="sh-sub">Complete cutoff analysis · {len(df_all)} colleges found</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI row ────────────────────────────────────────────────────────────
    total     = len(df_all)
    gov_n     = int((df_all["College Type"]=="Government").sum())
    pvt_n     = total - gov_n
    hi        = df_all["GOPEN"].max()
    lo        = df_all["GOPEN"].min()
    avg       = df_all["GOPEN"].mean()
    ab90      = int((df_all["GOPEN"]>=90).sum())
    ab80      = int((df_all["GOPEN"]>=80).sum())

    kpis = [
        ("🏛️", f"{total}",        "Total Colleges"),
        ("🏛️", f"{gov_n}",        "Government"),
        ("🏢", f"{pvt_n}",        "Private"),
        ("🔝", f"{hi:.2f}%",      "Highest Cutoff"),
        ("📉", f"{lo:.2f}%",      "Lowest Cutoff"),
        ("📊", f"{avg:.2f}%",     "Average"),
        ("🎯", f"{ab80}",         "Above 80%"),
        ("🌟", f"{ab90}",         "Above 90%"),
    ]
    html = '<div class="kpi-grid">'
    for ico, val, lbl in kpis:
        html += f'<div class="kpi"><div class="kpi-icon">{ico}</div><div class="kpi-val">{val}</div><div class="kpi-lbl">{lbl}</div></div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

    # ── Tabs ────────────────────────────────────────────────────────────────
    tab_list, tab_charts, tab_prob, tab_dl = st.tabs([
        "🏫  College List", "📊  Charts", "🎯  My Chances", "⬇️  Downloads"
    ])

    # ═══════════════════════════════════════════════════════════════════════
    # TAB 1 — College List
    # ═══════════════════════════════════════════════════════════════════════
    with tab_list:
        st.markdown('<div class="fbar">', unsafe_allow_html=True)
        c1,c2,c3,c4 = st.columns(4)
        with c1: type_f = st.selectbox("🏛️ Type",["All","Government","Private"],key="f_ty")
        with c2:
            dists = sorted(df_all["District"].unique())
            dist_f = st.selectbox("📍 District",["All Districts"]+dists,key="f_di")
        with c3: cut_f = st.selectbox("📈 Min Cutoff",["All","Above 50%","Above 60%","Above 70%","Above 80%","Above 90%"],key="f_cu")
        with c4: top_f = st.selectbox("🏆 Top N",["All","Top 10","Top 20","Top 50"],key="f_tp")
        st.markdown("</div>", unsafe_allow_html=True)

        fd = df_all.copy()
        if type_f != "All": fd = fd[fd["College Type"]==type_f]
        if dist_f != "All Districts": fd = fd[fd["District"]==dist_f]
        cmap = {"Above 50%":50,"Above 60%":60,"Above 70%":70,"Above 80%":80,"Above 90%":90}
        if cut_f in cmap: fd = fd[fd["GOPEN"]>=cmap[cut_f]]
        tmap = {"Top 10":10,"Top 20":20,"Top 50":50}
        if top_f in tmap: fd = fd.head(tmap[top_f])

        st.caption(f"**{len(fd)}** colleges match your filters")
        show_cols = ["Rank","College Name","GOPEN","College Type","District","Choice Code","PDF Page"]
        st.dataframe(
            fd[show_cols].style
              .background_gradient(subset=["GOPEN"], cmap="RdYlGn", vmin=50, vmax=100)
              .format({"GOPEN":"{:.2f}%"}),
            width="stretch", height=520,
        )

    # ═══════════════════════════════════════════════════════════════════════
    # TAB 2 — Charts
    # ═══════════════════════════════════════════════════════════════════════
    with tab_charts:
        ch1, ch2 = st.columns(2)
        tmpl = "plotly_dark" if IS_DARK else "plotly_white"
        paper_bg = "rgba(0,0,0,0)"
        plot_bg  = "rgba(0,0,0,0)"

        with ch1:
            top20 = df_all.head(20)
            sh_names = [n[:38]+"…" if len(n)>38 else n for n in top20["College Name"]]
            fig = px.bar(top20, x="GOPEN", y=sh_names, orientation="h",
                         color="GOPEN", color_continuous_scale="RdYlGn",
                         range_color=[50,100],
                         title="Top 20 Colleges by GOPEN Cutoff",
                         template=tmpl)
            fig.update_layout(paper_bgcolor=paper_bg, plot_bgcolor=plot_bg,
                              coloraxis_showscale=False, font_family="Outfit",
                              title_font_size=14, height=480,
                              margin=dict(l=5,r=10,t=40,b=5),
                              yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig, width="stretch")

        with ch2:
            fig2 = px.histogram(df_all, x="GOPEN", nbins=20,
                                color_discrete_sequence=["#6366f1"],
                                title="Cutoff Distribution", template=tmpl,
                                labels={"GOPEN":"GOPEN %"})
            fig2.update_layout(paper_bgcolor=paper_bg, plot_bgcolor=plot_bg,
                               font_family="Outfit", title_font_size=14, height=480,
                               margin=dict(l=5,r=10,t=40,b=5))
            fig2.update_traces(marker_line_color="#8b5cf6", marker_line_width=1)
            st.plotly_chart(fig2, width="stretch")

        ch3, ch4 = st.columns(2)
        with ch3:
            pie_d = df_all["College Type"].value_counts().reset_index()
            pie_d.columns = ["Type","Count"]
            fig3 = px.pie(pie_d, names="Type", values="Count",
                          color="Type", hole=0.45,
                          color_discrete_map={"Government":"#3b82f6","Private":"#a855f7"},
                          title="Government vs Private", template=tmpl)
            fig3.update_layout(paper_bgcolor=paper_bg, font_family="Outfit",
                               title_font_size=14, height=360,
                               margin=dict(l=5,r=5,t=40,b=5),
                               legend=dict(orientation="h",yanchor="bottom",y=-0.18))
            st.plotly_chart(fig3, width="stretch")

        with ch4:
            top_d = df_all["District"].value_counts().head(8).index.tolist()
            df_d = df_all[df_all["District"].isin(top_d)]
            fig4 = px.box(df_d, x="District", y="GOPEN", color="District",
                          title="Cutoff Range by District (Top 8)", template=tmpl)
            fig4.update_layout(paper_bgcolor=paper_bg, plot_bgcolor=plot_bg,
                               font_family="Outfit", title_font_size=14, height=360,
                               showlegend=False, xaxis_tickangle=-30,
                               margin=dict(l=5,r=5,t=40,b=60))
            st.plotly_chart(fig4, width="stretch")

    # ═══════════════════════════════════════════════════════════════════════
    # TAB 3 — My Chances  (ALL categories)
    # ═══════════════════════════════════════════════════════════════════════
    with tab_prob:
        # Collect all unique category codes across all colleges
        all_cats_present = sorted(set(
            cat
            for row_cats in df_all["Categories"]
            for cat in (row_cats.keys() if isinstance(row_cats, dict) else [])
        ))

        # Build label options for selectbox
        cat_options = []
        for c in all_cats_present:
            friendly = CATEGORY_LABELS.get(c, c)
            cat_options.append(f"{c}  —  {friendly}")

        st.markdown("""
        <div class="info-box">
          Enter your score and choose your reservation category to see college probabilities
          and a full category-wise cutoff table.
        </div>
        """, unsafe_allow_html=True)

        inp1, inp2 = st.columns([1, 2])
        with inp1:
            my_score = st.number_input("📊 Your Percentage / Percentile",
                                       min_value=0.0, max_value=100.0,
                                       value=80.0, step=0.5, key="my_score")
            st.markdown(f"""
            <div style="margin-top:.9rem;padding:1rem;background:var(--card);
              border:1px solid var(--border);border-radius:12px;text-align:center;">
              <div style="font-size:.72rem;color:var(--txt2);margin-bottom:.2rem;
                letter-spacing:.5px;text-transform:uppercase;">Your Score</div>
              <div style="font-size:2.4rem;font-weight:800;color:var(--a1);">
                {my_score:.1f}%
              </div>
            </div>
            """, unsafe_allow_html=True)

        with inp2:
            if cat_options:
                sel_cat_str = st.selectbox(
                    "🏷️ Your Reservation Category",
                    cat_options,
                    index=0,
                    key="cat_sel",
                    help="Select the category under which you will apply"
                )
                sel_cat = sel_cat_str.split("  —  ")[0].strip()
                friendly_cat = CATEGORY_LABELS.get(sel_cat, sel_cat)
                st.markdown(f'<div style="margin-top:.5rem;"><span class="cat-badge">{sel_cat}</span> {friendly_cat}</div>',
                            unsafe_allow_html=True)
            else:
                sel_cat = "GOPEN"
                friendly_cat = "Open (General)"

        # ── Get per-college cutoff for selected category ──────────────────────
        def get_cat_val(row, cat):
            d = row.get("Categories", {})
            if isinstance(d, dict):
                return d.get(cat)
            return None

        df_w = df_all.copy()
        df_w["SelCatVal"] = df_w.apply(lambda r: get_cat_val(r, sel_cat), axis=1)
        df_w_valid = df_w.dropna(subset=["SelCatVal"])

        # Dynamic brackets relative to student score
        df_dream  = df_w_valid[df_w_valid["SelCatVal"] > my_score]
        df_target = df_w_valid[(df_w_valid["SelCatVal"] >= my_score - 5) &
                               (df_w_valid["SelCatVal"] <= my_score)]
        df_safe   = df_w_valid[df_w_valid["SelCatVal"] < my_score - 5]

        st.markdown(f"""
        <div class="tier-grid">
          <div class="tier t-dream">
            <div class="tier-lbl">🔴 Dream</div>
            <div class="tier-cnt">{len(df_dream)}</div>
            <div class="tier-desc">
              {sel_cat} cutoff &gt; {my_score:.1f}%<br>
              Admission probability: <b>10–35%</b>
            </div>
          </div>
          <div class="tier t-target">
            <div class="tier-lbl">🟡 Target</div>
            <div class="tier-cnt">{len(df_target)}</div>
            <div class="tier-desc">
              {sel_cat} cutoff {my_score-5:.1f}–{my_score:.1f}%<br>
              Admission probability: <b>40–75%</b>
            </div>
          </div>
          <div class="tier t-safe">
            <div class="tier-lbl">🟢 Safe</div>
            <div class="tier-cnt">{len(df_safe)}</div>
            <div class="tier-desc">
              {sel_cat} cutoff &lt; {my_score-5:.1f}%<br>
              Admission probability: <b>80–99%</b>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Tier expanders with college lists ─────────────────────────────────
        for lbl, tier_df, emj, prob in [
            ("Dream Colleges",  df_dream,  "🔴", "10–35%"),
            ("Target Colleges", df_target, "🟡", "40–75%"),
            ("Safe Colleges",   df_safe,   "🟢", "80–99%"),
        ]:
            if not tier_df.empty:
                with st.expander(
                    f"{emj} {lbl} — {len(tier_df)} colleges  |  Prob: **{prob}**",
                    expanded=(lbl == "Target Colleges")
                ):
                    scols = ["Rank","College Name","SelCatVal","GOPEN","College Type","District"]
                    rename_map = {"SelCatVal": f"{sel_cat} Cutoff %"}
                    st.dataframe(
                        tier_df[scols].rename(columns=rename_map).style
                          .background_gradient(
                              subset=[f"{sel_cat} Cutoff %"],
                              cmap="RdYlGn", vmin=50, vmax=100
                          )
                          .format({f"{sel_cat} Cutoff %":"{:.2f}%", "GOPEN":"{:.2f}%"}),
                        width="stretch", height=280,
                    )

        # ── All Categories Pivot Table ────────────────────────────────────────
        st.markdown("---")
        st.markdown(f"""
        <div class="sh" style="margin-top:0.5rem;">
          <div class="sh-icon">📋</div>
          <div>
            <div class="sh-title">All-Category Cutoff Table</div>
            <div class="sh-sub">
              Every category's Stage-I cutoff for each college · highlighted column = your category ({sel_cat})
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Which categories are actually present in the dataset?
        pivot_cats = sorted(set(
            c for row_cats in df_all["Categories"]
            for c in (row_cats.keys() if isinstance(row_cats, dict) else [])
        ))

        # Filter controls
        pv1, pv2 = st.columns([1, 2])
        with pv1:
            pv_type = st.selectbox("College Type", ["All","Government","Private"], key="pv_ty")
        with pv2:
            pv_top = st.selectbox("Show", ["All Colleges","Top 20","Top 50"], key="pv_tp")

        df_pv = df_all.copy()
        if pv_type != "All": df_pv = df_pv[df_pv["College Type"]==pv_type]
        if pv_top == "Top 20": df_pv = df_pv.head(20)
        elif pv_top == "Top 50": df_pv = df_pv.head(50)

        # Build pivot rows
        pivot_rows = []
        for _, row in df_pv.iterrows():
            cats_d = row["Categories"] if isinstance(row["Categories"], dict) else {}
            pr = {
                "Rank": row["Rank"],
                "College": (row["College Name"][:45] + "…"
                            if len(row["College Name"]) > 45
                            else row["College Name"]),
                "Type": row["College Type"],
            }
            for cat in pivot_cats:
                pr[cat] = cats_d.get(cat)
            pivot_rows.append(pr)

        df_pivot = pd.DataFrame(pivot_rows)

        # Format and display
        num_cols = [c for c in pivot_cats if c in df_pivot.columns]
        fmt_dict = {c: "{:.1f}" for c in num_cols}

        # Highlight user's selected category column
        def highlight_sel_col(s):
            return [
                f"background-color: {'rgba(99,102,241,0.25)' if IS_DARK else 'rgba(99,102,241,0.12)'}; "
                f"font-weight:600; color:{'#c7d2fe' if IS_DARK else '#4f46e5'};"
                if s.name == sel_cat else ""
                for _ in s
            ]

        styled = df_pivot.style.format(fmt_dict, na_rep="—")
        if sel_cat in df_pivot.columns:
            styled = styled.apply(highlight_sel_col, subset=[sel_cat])
        styled = styled.background_gradient(
            subset=[c for c in num_cols if c in df_pivot.columns and c != sel_cat],
            cmap="RdYlGn", vmin=50, vmax=100
        )

        st.dataframe(styled, width="stretch", height=480)

        # Category key / legend
        st.markdown("**Category Key:**")
        legend_html = ""
        for cat in pivot_cats:
            label = CATEGORY_LABELS.get(cat, cat)
            legend_html += f'<span class="cat-badge">{cat} = {label}</span> '
        st.markdown(legend_html, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════
    # TAB 4 — Downloads
    # ═══════════════════════════════════════════════════════════════════════
    with tab_dl:
        st.markdown("""
        <div class="sh" style="margin-top:.5rem;">
          <div class="sh-icon">⬇️</div>
          <div>
            <div class="sh-title">Download Reports</div>
            <div class="sh-sub">Choose a subset · export as CSV, Excel or PDF</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        subsets = {
            f"All {course} Colleges ({total})":               df_all,
            f"Government Colleges ({gov_n})":                 df_all[df_all["College Type"]=="Government"],
            f"Private Colleges ({pvt_n})":                    df_all[df_all["College Type"]=="Private"],
            f"Above 90% ({ab90})":                            df_all[df_all["GOPEN"]>=90],
            f"Above 80% ({ab80})":                            df_all[df_all["GOPEN"]>=80],
            f"Above 70% ({int((df_all['GOPEN']>=70).sum())})": df_all[df_all["GOPEN"]>=70],
            f"Above 60% ({int((df_all['GOPEN']>=60).sum())})": df_all[df_all["GOPEN"]>=60],
            f"Above 50% ({int((df_all['GOPEN']>=50).sum())})": df_all[df_all["GOPEN"]>=50],
            "Top 10 Colleges":                                 df_all.head(10),
            "Top 20 Colleges":                                 df_all.head(20),
            "Top 50 Colleges":                                 df_all.head(50),
        }

        dl_sub = st.selectbox("Select subset:", list(subsets.keys()), key="dl_sub")
        dl_df  = subsets[dl_sub]
        st.caption(f"This subset contains **{len(dl_df)} colleges**")

        d1, d2, d3 = st.columns(3)
        safe_name = re.sub(r"[^\w\s-]","",course).strip().replace(" ","_")
        fname = f"{safe_name}_{dl_sub[:18].replace(' ','_')}"

        with d1:
            out_df = dl_df.drop(columns=["Categories"], errors="ignore")
            st.download_button("📥 Download CSV",
                               out_df.to_csv(index=False).encode(),
                               f"{fname}.csv", "text/csv",
                               width="stretch", key="dl_csv")
        with d2:
            st.download_button("📊 Download Excel",
                               gen_excel(dl_df),
                               f"{fname}.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               width="stretch", key="dl_xl")
        with d3:
            st.download_button("📄 Download PDF",
                               gen_pdf(dl_df, course, dl_sub),
                               f"{fname}.pdf", "application/pdf",
                               width="stretch", key="dl_pdf")

        if not dl_df.empty:
            st.markdown("---")
            st.markdown("**Preview (first 10 rows):**")
            preview_df = dl_df.drop(columns=["Categories"], errors="ignore").head(10)
            st.dataframe(
                preview_df[["Rank","College Name","GOPEN","College Type","District"]].style
                  .format({"GOPEN":"{:.2f}%"}),
                width="stretch",
            )

# ─────────────────────────────────────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center;color:var(--txt3);font-size:.76rem;
            padding:.8rem 0 .4rem;font-family:'Inter',sans-serif;">
  CAP Round College Finder · Built with Streamlit &amp; PyMuPDF
</div>
""", unsafe_allow_html=True)
