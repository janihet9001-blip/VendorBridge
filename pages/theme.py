VENDORBRIDGE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

/* ── Reset & Base ── */
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { font-family: 'Inter', sans-serif; }

/* ── Hide Streamlit default elements ── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

/* ── App background — deep navy ── */
[data-testid="stAppViewContainer"] {
    background: #151929 !important;
    min-height: 100vh;
}
[data-testid="stMain"] {
    background: #151929 !important;
}
[data-testid="block-container"] {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 1400px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0b1120 !important;
    border-right: 1px solid #1a2540 !important;
    min-width: 220px !important;
    max-width: 220px !important;
}
[data-testid="stSidebar"] * {
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: none !important;
    color: rgba(255,255,255,0.55) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    text-align: left !important;
    width: 100% !important;
    padding: 8px 14px !important;
    border-radius: 8px !important;
    transition: background 0.15s, color 0.15s !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,255,255,0.06) !important;
    color: #fff !important;
    box-shadow: none !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #1a1f3c; }
::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.4); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(108,99,255,0.7); }

/* ══════════════════════════════════════════
   GREETING CARD
══════════════════════════════════════════ */
.greet-card {
    background: linear-gradient(135deg, #2d3561 0%, #1a1f3c 60%, #23194a 100%);
    border-radius: 18px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.8rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 24px rgba(0,0,0,0.25);
    border: 1px solid rgba(108,99,255,0.2);
}
.greet-card::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(108,99,255,0.25) 0%, transparent 70%);
    pointer-events: none;
}
.greet-card::after {
    content: '';
    position: absolute;
    bottom: -40px; left: 30%;
    width: 160px; height: 160px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(139,92,246,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.greet-name {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.6rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
    position: relative; z-index: 1;
}
.greet-role {
    font-size: 0.82rem;
    color: rgba(168,178,216,0.8);
    margin-top: 0.3rem;
    font-weight: 500;
    position: relative; z-index: 1;
}
.greet-time {
    font-size: 0.75rem;
    color: rgba(168,178,216,0.5);
    margin-top: 0.6rem;
    position: relative; z-index: 1;
}
.greet-purple-pill {
    display: inline-block;
    background: rgba(108,99,255,0.25);
    color: #c4b5fd;
    border: 1px solid rgba(108,99,255,0.35);
    border-radius: 20px;
    padding: 3px 14px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    position: relative; z-index: 1;
    margin-top: 0.8rem;
}

/* ══════════════════════════════════════════
   SECTION HEADER
══════════════════════════════════════════ */
.vb-section {
    font-family: 'Inter', sans-serif;
    font-size: 0.72rem;
    font-weight: 700;
    color: #6b7db3;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin: 1.8rem 0 1rem;
}
.vb-section::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(108,99,255,0.25), transparent);
}

/* ══════════════════════════════════════════
   STAT / KPI CARDS  (white)
══════════════════════════════════════════ */
.vb-stat-card {
    background: #ffffff;
    border-radius: 16px;
    padding: 1.4rem 1.5rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 2px 16px rgba(0,0,0,0.13), 0 1px 3px rgba(0,0,0,0.08);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    height: 100%;
}
.vb-stat-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 32px rgba(0,0,0,0.18);
}
.vb-stat-card .stat-accent {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent, linear-gradient(90deg,#6c63ff,#8b5cf6));
    border-radius: 16px 16px 0 0;
}
.vb-stat-card .stat-icon {
    width: 46px; height: 46px;
    border-radius: 12px;
    background: var(--icon-bg, rgba(108,99,255,0.1));
    display: flex; align-items: center; justify-content: center;
    font-size: 1.35rem;
    margin-bottom: 1rem;
}
.vb-stat-card .stat-label {
    font-size: 0.70rem;
    font-weight: 700;
    color: #8896b3;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    margin-bottom: 0.4rem;
}
.vb-stat-card .stat-value {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 2.3rem;
    font-weight: 800;
    color: #1a1f3c;
    line-height: 1;
    letter-spacing: -0.03em;
}
.vb-stat-card .stat-sub {
    font-size: 0.74rem;
    color: #8896b3;
    margin-top: 0.5rem;
}
.vb-stat-card .stat-delta-up {
    font-size: 0.74rem;
    color: #10b981;
    font-weight: 600;
    margin-top: 0.5rem;
}
.vb-stat-card .stat-delta-down {
    font-size: 0.74rem;
    color: #ef4444;
    font-weight: 600;
    margin-top: 0.5rem;
}

/* ══════════════════════════════════════════
   CONTENT CARDS  (white, left border)
══════════════════════════════════════════ */
.vb-content-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 1.4rem 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.1);
    border-left: 4px solid var(--left-border, #6c63ff);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.vb-content-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(0,0,0,0.14);
}
.card-header-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 1rem;
}
.card-company-name {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #1a1f3c;
}
.card-contact-sub {
    font-size: 0.76rem;
    color: #8896b3;
    margin-top: 0.2rem;
}
.info-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.9rem;
    margin-bottom: 0.8rem;
}
.info-label {
    font-size: 0.65rem;
    font-weight: 700;
    color: #a8b2cc;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.2rem;
}
.info-value {
    font-size: 0.82rem;
    color: #2d3561;
    font-weight: 500;
    line-height: 1.4;
}

/* ══════════════════════════════════════════
   BADGES
══════════════════════════════════════════ */
.badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    white-space: nowrap;
}
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-yellow { background: #fef3c7; color: #92400e; }
.badge-red    { background: #fee2e2; color: #991b1b; }
.badge-blue   { background: #dbeafe; color: #1e40af; }
.badge-gray   { background: #f1f5f9; color: #475569; }
.badge-purple { background: #ede9fe; color: #6c63ff; }
.badge-orange { background: #ffedd5; color: #c2410c; }

/* ══════════════════════════════════════════
   TABLE  (white card)
══════════════════════════════════════════ */
.vb-table-wrap {
    background: #ffffff;
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 2px 14px rgba(0,0,0,0.10);
}
.vb-table-wrap table {
    width: 100%;
    border-collapse: collapse;
}
.vb-table-wrap thead tr {
    background: #f8f9ff;
    border-bottom: 2px solid #e8ecff;
}
.vb-table-wrap thead th {
    padding: 0.85rem 1.2rem;
    text-align: left;
    color: #6b7db3;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.vb-table-wrap tbody tr {
    border-bottom: 1px solid #f0f2ff;
    transition: background 0.15s;
}
.vb-table-wrap tbody tr:last-child { border-bottom: none; }
.vb-table-wrap tbody tr:hover { background: #f8f9ff; }
.vb-table-wrap tbody td {
    padding: 0.85rem 1.2rem;
    font-size: 0.83rem;
    color: #2d3561;
}
.vb-table-wrap .mono {
    font-family: 'Courier New', monospace;
    font-size: 0.78rem;
    color: #6c63ff;
    font-weight: 600;
    background: rgba(108,99,255,0.08);
    padding: 2px 8px;
    border-radius: 6px;
}

/* ══════════════════════════════════════════
   ACTIVITY FEED
══════════════════════════════════════════ */
.vb-activity {
    background: #ffffff;
    border-radius: 14px;
    padding: 0.5rem 1.4rem;
    box-shadow: 0 2px 14px rgba(0,0,0,0.10);
}
.act-row {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    padding: 0.8rem 0;
    border-bottom: 1px solid #f0f2ff;
}
.act-row:last-child { border-bottom: none; }
.act-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #6c63ff;
    margin-top: 0.38rem;
    flex-shrink: 0;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.15);
}
.act-action {
    font-size: 0.84rem;
    color: #1a1f3c;
    font-weight: 500;
}
.act-module { color: #6c63ff; }
.act-detail { font-size: 0.74rem; color: #8896b3; margin-top: 2px; }
.act-time {
    font-size: 0.70rem;
    color: #a8b2cc;
    margin-left: auto;
    white-space: nowrap;
    flex-shrink: 0;
    text-align: right;
    line-height: 1.5;
}

/* ══════════════════════════════════════════
   REJECTION BOX
══════════════════════════════════════════ */
.reject-box {
    background: #fff5f5;
    border: 1px solid #fecaca;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    margin-top: 0.8rem;
}
.reject-box-label {
    font-size: 0.65rem;
    font-weight: 700;
    color: #f87171;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.3rem;
}
.reject-box-text { font-size: 0.82rem; color: #dc2626; line-height: 1.5; }

/* ══════════════════════════════════════════
   EMPTY STATE & INFO BANNER
══════════════════════════════════════════ */
.empty-state {
    background: #f8f9ff;
    color: #8896b3;
    text-align: center;
    padding: 3rem 1rem;
    border: 1px dashed #d0d8ff;
    border-radius: 14px;
    font-size: 0.85rem;
}
.info-banner {
    background: #eff6ff;
    border-left: 3px solid #6c63ff;
    border-radius: 0 10px 10px 0;
    padding: 0.8rem 1.1rem;
    color: #4c5d9a;
    font-size: 0.83rem;
    margin-bottom: 1rem;
}

/* ══════════════════════════════════════════
   STREAMLIT WIDGET OVERRIDES
══════════════════════════════════════════ */
/* Plotly charts */
.stPlotlyChart { border-radius: 14px; overflow: hidden; }

/* Tabs */
div[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: #1e2347 !important;
    border-radius: 10px !important;
    padding: 4px !important;
    gap: 2px !important;
    border: none !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"] {
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    color: #6b7db3 !important;
    padding: 0.45rem 1.1rem !important;
    background: transparent !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    color: #ffffff !important;
    box-shadow: 0 2px 10px rgba(108,99,255,0.3) !important;
}

/* Text inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.25) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.84rem !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #6c63ff !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.15) !important;
}
.stTextInput > label, .stTextArea > label,
.stSelectbox > label, .stNumberInput > label,
.stDateInput > label, .stMultiSelect > label {
    color: #8896b3 !important;
    font-size: 0.78rem !important;
    font-weight: 500 !important;
}

/* Select box */
.stSelectbox > div > div {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.25) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* Number input */
.stNumberInput > div > div > input {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.25) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* Date input */
.stDateInput > div > div > input {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.25) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* Buttons */
button[kind="primary"], .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important;
    border-radius: 8px !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 4px 15px rgba(108,99,255,0.35) !important;
    transition: all 0.2s ease !important;
}
button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(108,99,255,0.45) !important;
}
button[kind="secondary"], .stButton > button {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.25) !important;
    border-radius: 8px !important;
    color: #a8b2d8 !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
}

/* Expander */
.stExpander {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.15) !important;
    border-radius: 12px !important;
}
.stExpander summary { color: #a8b2d8 !important; font-size: 0.83rem !important; }

/* Form */
.stForm {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.15) !important;
    border-radius: 12px !important;
    padding: 1.2rem !important;
}

/* Alerts */
div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }

/* Metric widgets */
div[data-testid="stMetric"] {
    background: #ffffff !important;
    border-radius: 14px !important;
    padding: 1.2rem !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.1) !important;
}
div[data-testid="stMetric"] label {
    color: #8896b3 !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #1a1f3c !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 800 !important;
}

/* Multiselect */
.stMultiSelect > div > div {
    background: #1e2347 !important;
    border: 1px solid rgba(108,99,255,0.25) !important;
    border-radius: 10px !important;
}
span[data-baseweb="tag"] {
    background: rgba(108,99,255,0.25) !important;
    color: #c4b5fd !important;
    border-radius: 6px !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #1e2347 !important;
    border: 1px dashed rgba(108,99,255,0.35) !important;
    border-radius: 10px !important;
}

/* Divider */
hr { border-color: rgba(108,99,255,0.15) !important; }

/* Columns gap fix */
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""