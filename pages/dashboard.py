import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from database import get_conn

VENDORBRIDGE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

* { box-sizing: border-box; }
html, body { font-family: 'Inter', sans-serif; }

#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
header    { visibility: hidden; }
[data-testid="stSidebarNav"] { display: none !important; }

/* ── App background — light grey ── */
[data-testid="stAppViewContainer"] {
    background: #f0f2f8 !important;
    min-height: 100vh;
}
[data-testid="stMain"] {
    background: #f0f2f8 !important;
}
[data-testid="block-container"] {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 1400px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #e8eaf6; }
::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.35); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(108,99,255,0.6); }

/* ══════════════════════════════════════════
   GREETING CARD  — light purple gradient
══════════════════════════════════════════ */
.greet-card {
    background: linear-gradient(135deg, #6c63ff 0%, #8b5cf6 50%, #a78bfa 100%);
    border-radius: 20px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.8rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(108,99,255,0.3);
}
.greet-card::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 240px; height: 240px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.greet-card::after {
    content: '';
    position: absolute;
    bottom: -50px; left: 25%;
    width: 180px; height: 180px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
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
    color: rgba(255,255,255,0.8);
    margin-top: 0.3rem;
    font-weight: 500;
    position: relative; z-index: 1;
}
.greet-time {
    font-size: 0.75rem;
    color: rgba(255,255,255,0.6);
    margin-top: 0.6rem;
    position: relative; z-index: 1;
}
.greet-purple-pill {
    display: inline-block;
    background: rgba(255,255,255,0.2);
    color: #ffffff;
    border: 1px solid rgba(255,255,255,0.35);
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
    font-size: 0.72rem;
    font-weight: 700;
    color: #6c63ff;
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
    background: linear-gradient(90deg, rgba(108,99,255,0.3), transparent);
}

/* ══════════════════════════════════════════
   STAT / KPI CARDS  — white with shadows
══════════════════════════════════════════ */
.vb-stat-card {
    background: #ffffff;
    border-radius: 18px;
    padding: 1.4rem 1.5rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.08), 0 1px 3px rgba(0,0,0,0.05);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    border: 1px solid rgba(108,99,255,0.08);
}
.vb-stat-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 32px rgba(108,99,255,0.15), 0 2px 8px rgba(0,0,0,0.06);
}
.vb-stat-card .stat-accent {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent, linear-gradient(90deg,#6c63ff,#8b5cf6));
    border-radius: 18px 18px 0 0;
}
.vb-stat-card .stat-icon {
    width: 46px; height: 46px;
    border-radius: 14px;
    background: var(--icon-bg, rgba(108,99,255,0.08));
    display: flex; align-items: center; justify-content: center;
    font-size: 1.35rem;
    margin-bottom: 1rem;
}
.vb-stat-card .stat-label {
    font-size: 0.70rem;
    font-weight: 700;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    margin-bottom: 0.4rem;
}
.vb-stat-card .stat-value {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    color: #111827;
    line-height: 1;
    letter-spacing: -0.03em;
}
.vb-stat-card .stat-sub {
    font-size: 0.74rem;
    color: #9ca3af;
    margin-top: 0.5rem;
}

/* ══════════════════════════════════════════
   CONTENT CARDS
══════════════════════════════════════════ */
.vb-content-card {
    background: #ffffff;
    border-radius: 16px;
    padding: 1.4rem 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
    border-left: 4px solid var(--left-border, #6c63ff);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.vb-content-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(108,99,255,0.12);
}
.card-company-name {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1rem; font-weight: 700; color: #111827;
}
.card-contact-sub { font-size: 0.76rem; color: #9ca3af; margin-top: 0.2rem; }
.info-grid {
    display: grid; grid-template-columns: repeat(3,1fr);
    gap: 0.9rem; margin-bottom: 0.8rem;
}
.info-label {
    font-size: 0.65rem; font-weight: 700; color: #d1d5db;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.2rem;
}
.info-value { font-size: 0.82rem; color: #374151; font-weight: 500; line-height: 1.4; }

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
.badge-gray   { background: #f3f4f6; color: #6b7280; }
.badge-purple { background: #ede9fe; color: #6c63ff; }
.badge-orange { background: #ffedd5; color: #c2410c; }

/* ══════════════════════════════════════════
   TABLE
══════════════════════════════════════════ */
.vb-table-wrap {
    background: #ffffff;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
    margin-bottom: 1.5rem;
}
.vb-table-wrap table { width: 100%; border-collapse: collapse; }
.vb-table-wrap thead tr {
    background: #fafbff;
    border-bottom: 2px solid #ede9fe;
}
.vb-table-wrap thead th {
    padding: 0.85rem 1.2rem;
    text-align: left;
    color: #6c63ff;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.vb-table-wrap tbody tr {
    border-bottom: 1px solid #f3f4f6;
    transition: background 0.15s;
}
.vb-table-wrap tbody tr:last-child { border-bottom: none; }
.vb-table-wrap tbody tr:hover { background: #fafbff; }
.vb-table-wrap tbody td { padding: 0.85rem 1.2rem; font-size: 0.83rem; color: #374151; }
.vb-table-wrap .mono {
    font-family: 'Courier New', monospace;
    font-size: 0.78rem; color: #6c63ff; font-weight: 600;
    background: rgba(108,99,255,0.07);
    padding: 2px 8px; border-radius: 6px;
}

/* ══════════════════════════════════════════
   ACTIVITY FEED
══════════════════════════════════════════ */
.vb-activity {
    background: #ffffff;
    border-radius: 16px;
    padding: 0.5rem 1.4rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
}
.act-row {
    display: flex; align-items: flex-start; gap: 1rem;
    padding: 0.8rem 0; border-bottom: 1px solid #f3f4f6;
}
.act-row:last-child { border-bottom: none; }
.act-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #6c63ff; margin-top: 0.38rem; flex-shrink: 0;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.12);
}
.act-action { font-size: 0.84rem; color: #111827; font-weight: 500; }
.act-module { color: #6c63ff; }
.act-detail { font-size: 0.74rem; color: #9ca3af; margin-top: 2px; }
.act-time {
    font-size: 0.70rem; color: #d1d5db; margin-left: auto;
    white-space: nowrap; text-align: right; line-height: 1.5;
}

/* ══════════════════════════════════════════
   REJECTION BOX
══════════════════════════════════════════ */
.reject-box {
    background: #fff5f5; border: 1px solid #fecaca;
    border-radius: 10px; padding: 0.9rem 1.1rem; margin-top: 0.8rem;
}
.reject-box-label {
    font-size: 0.65rem; font-weight: 700; color: #f87171;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.3rem;
}
.reject-box-text { font-size: 0.82rem; color: #dc2626; line-height: 1.5; }

/* ══════════════════════════════════════════
   EMPTY STATE & INFO BANNER
══════════════════════════════════════════ */
.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 3rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem;
}
.info-banner {
    background: #ede9fe; border-left: 3px solid #6c63ff;
    border-radius: 0 10px 10px 0; padding: 0.8rem 1.1rem;
    color: #4c1d95; font-size: 0.83rem; margin-bottom: 1rem;
}

/* ══════════════════════════════════════════
   CHART CONTAINER
══════════════════════════════════════════ */
.chart-container {
    background: #ffffff; border-radius: 16px; padding: 1.2rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
}

/* ══════════════════════════════════════════
   STREAMLIT WIDGET OVERRIDES
══════════════════════════════════════════ */
.stPlotlyChart { border-radius: 16px; overflow: hidden; }

div[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: #ede9fe !important;
    border-radius: 10px !important;
    padding: 4px !important; gap: 2px !important; border: none !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"] {
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.82rem !important; font-weight: 500 !important;
    color: #6b7280 !important; padding: 0.45rem 1.1rem !important;
    background: transparent !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    color: #ffffff !important;
    box-shadow: 0 2px 10px rgba(108,99,255,0.3) !important;
}

.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important;
    color: #111827 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.84rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #6c63ff !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.12) !important;
}
.stTextInput > label, .stTextArea > label,
.stSelectbox > label, .stNumberInput > label,
.stDateInput > label, .stMultiSelect > label {
    color: #6b7280 !important;
    font-size: 0.78rem !important; font-weight: 600 !important;
}

.stSelectbox > div > div {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; color: #111827 !important;
}
.stNumberInput > div > div > input {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; color: #111827 !important;
}
.stDateInput > div > div > input {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; color: #111827 !important;
}

button[kind="primary"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important; border-radius: 8px !important;
    color: #ffffff !important; font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 4px 15px rgba(108,99,255,0.35) !important;
    transition: all 0.2s ease !important;
}
button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(108,99,255,0.45) !important;
}
.stButton > button {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important; color: #374151 !important;
    font-weight: 500 !important; font-family: 'Inter', sans-serif !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stButton > button:hover {
    border-color: #6c63ff !important; color: #6c63ff !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.1) !important;
}

.stExpander {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 12px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stExpander summary { color: #374151 !important; font-size: 0.83rem !important; }

.stForm {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 12px !important; padding: 1.2rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}

div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }

div[data-testid="stMetric"] {
    background: #ffffff !important; border-radius: 16px !important;
    padding: 1.2rem !important;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07) !important;
    border: 1px solid rgba(108,99,255,0.08) !important;
}
div[data-testid="stMetric"] label {
    color: #9ca3af !important; font-size: 0.75rem !important;
    font-weight: 600 !important; text-transform: uppercase !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #111827 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 800 !important;
}

.stMultiSelect > div > div {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important; border-radius: 10px !important;
}
span[data-baseweb="tag"] {
    background: rgba(108,99,255,0.1) !important;
    color: #6c63ff !important; border-radius: 6px !important;
}

[data-testid="stFileUploader"] {
    background: #fafbff !important;
    border: 1px dashed rgba(108,99,255,0.35) !important;
    border-radius: 10px !important;
}

hr { border-color: #f3f4f6 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""


def stat_card(label, value, icon, accent, icon_bg, sub=""):
    return f"""
    <div class="vb-stat-card" style="--accent:{accent};--icon-bg:{icon_bg};">
        <div class="stat-accent"></div>
        <div class="stat-icon">{icon}</div>
        <div class="stat-label">{label}</div>
        <div class="stat-value">{value}</div>
        {"<div class='stat-sub'>" + sub + "</div>" if sub else ""}
    </div>
    """


def badge(text, kind="gray"):
    return f'<span class="badge badge-{kind}">{text}</span>'


def section_header(icon, title):
    st.markdown(
        f'<div class="vb-section">{icon}&nbsp;{title}</div>',
        unsafe_allow_html=True,
    )


def chart_layout(fig, height=320):
    fig.update_layout(
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family="Inter", color="#9ca3af", size=11),
        margin=dict(l=10, r=10, t=30, b=10),
        height=height,
        xaxis=dict(
            gridcolor="rgba(108,99,255,0.07)",
            linecolor="rgba(108,99,255,0.12)",
            tickfont=dict(color="#9ca3af"),
        ),
        yaxis=dict(
            gridcolor="rgba(108,99,255,0.07)",
            linecolor="rgba(108,99,255,0.12)",
            tickfont=dict(color="#9ca3af"),
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0.95)",
            bordercolor="#e5e7eb",
            font=dict(color="#374151")
        ),
    )
    return fig


# ════════════════════════════════════════════════════════════════════════════
def show(user):
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    role = user["role"]
    conn = get_conn()

    from datetime import datetime
    hour = datetime.now().hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
    role_label = role.replace("_", " ").title()

    st.markdown(f"""
    <div class="greet-card">
        <div class="greet-name">{greeting}, {user['name']} 👋</div>
        <div class="greet-role">VendorBridge ERP &nbsp;·&nbsp; {role_label}</div>
        <div class="greet-time">{datetime.now().strftime("%A, %B %d %Y  ·  %H:%M")}</div>
        <div class="greet-purple-pill">Here's what's happening with your procurement activities.</div>
    </div>
    """, unsafe_allow_html=True)

    if role in ("admin", "procurement_officer", "manager"):
        _admin_dashboard(user, conn, role)
    else:
        _vendor_dashboard(user, conn)

    conn.close()


# ════════════════════════════════════════════════════════════════════════════
def _admin_dashboard(user, conn, role):

    c1, c2, c3, c4 = st.columns(4)

    pending_approvals = conn.execute("SELECT COUNT(*) FROM approvals WHERE status='pending'").fetchone()[0]
    active_rfqs       = conn.execute("SELECT COUNT(*) FROM rfqs WHERE status='open'").fetchone()[0]
    total_pos         = conn.execute("SELECT COUNT(*) FROM purchase_orders").fetchone()[0]
    total_invoices    = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]

    with c1:
        st.markdown(stat_card(
            "Pending Approvals", pending_approvals, "✅",
            "linear-gradient(90deg,#f59e0b,#f97316)",
            "rgba(245,158,11,0.1)", sub="Awaiting review"
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(stat_card(
            "Open RFQs", active_rfqs, "📋",
            "linear-gradient(90deg,#6c63ff,#8b5cf6)",
            "rgba(108,99,255,0.08)", sub="Open for quotation"
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(stat_card(
            "Purchase Orders", total_pos, "📦",
            "linear-gradient(90deg,#10b981,#06b6d4)",
            "rgba(16,185,129,0.08)", sub="Total issued"
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(stat_card(
            "Invoices", total_invoices, "🧾",
            "linear-gradient(90deg,#8b5cf6,#ec4899)",
            "rgba(139,92,246,0.08)", sub="Total generated"
        ), unsafe_allow_html=True)

    if role == "admin":
        st.markdown("<div style='margin-top:.9rem'></div>", unsafe_allow_html=True)
        ca, cb, cc = st.columns(3)

        pending_vendors = conn.execute("SELECT COUNT(*) FROM vendors WHERE status='pending'").fetchone()[0]
        active_vendors  = conn.execute("SELECT COUNT(*) FROM vendors WHERE status='active'").fetchone()[0]
        unpaid_invoices = conn.execute("SELECT COUNT(*) FROM invoices WHERE status='unpaid'").fetchone()[0]

        with ca:
            st.markdown(stat_card(
                "Pending Vendors", pending_vendors, "🏢",
                "linear-gradient(90deg,#f97316,#ef4444)",
                "rgba(249,115,22,0.08)", sub="Awaiting approval"
            ), unsafe_allow_html=True)
        with cb:
            st.markdown(stat_card(
                "Active Vendors", active_vendors, "✔️",
                "linear-gradient(90deg,#10b981,#34d399)",
                "rgba(16,185,129,0.08)", sub="Registered & active"
            ), unsafe_allow_html=True)
        with cc:
            st.markdown(stat_card(
                "Unpaid Invoices", unpaid_invoices, "💳",
                "linear-gradient(90deg,#ef4444,#f43f5e)",
                "rgba(239,68,68,0.08)", sub="Pending payment"
            ), unsafe_allow_html=True)

    st.markdown("<div style='margin-top:1.2rem'></div>", unsafe_allow_html=True)

    left, right = st.columns([3, 2])

    with left:
        section_header("📈", "Monthly Spend Trend")
        rows = conn.execute("""
            SELECT strftime('%b %Y', created_at) AS month,
                   strftime('%Y-%m', created_at) AS sort_key,
                   SUM(grand_total) AS total
            FROM purchase_orders
            WHERE created_at >= date('now','-6 months')
            GROUP BY sort_key ORDER BY sort_key
        """).fetchall()

        if rows:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=[r[0] for r in rows],
                y=[r[2] for r in rows],
                marker=dict(
                    color=[r[2] for r in rows],
                    colorscale=[
                        [0,   "rgba(108,99,255,0.3)"],
                        [0.5, "rgba(108,99,255,0.65)"],
                        [1,   "#6c63ff"],
                    ],
                    line=dict(width=0),
                ),
                text=[f"₹{r[2]:,.0f}" for r in rows],
                textposition="outside",
                textfont=dict(size=10, color="#9ca3af"),
            ))
            st.plotly_chart(chart_layout(fig), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-state">No spend data yet</div>', unsafe_allow_html=True)

    with right:
        section_header("🥧", "Quotation Status")
        q_rows = conn.execute("SELECT status, COUNT(*) FROM quotations GROUP BY status").fetchall()

        if q_rows:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            labels = [r[0].replace("_", " ").title() for r in q_rows]
            values = [r[1] for r in q_rows]
            colors = ["#6c63ff", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]
            fig3 = go.Figure(go.Pie(
                labels=labels, values=values, hole=0.6,
                marker=dict(colors=colors[:len(labels)], line=dict(color="#ffffff", width=2)),
                textinfo="label+percent",
                textfont=dict(size=10, color="#374151"),
            ))
            fig3.update_layout(showlegend=False)
            st.plotly_chart(chart_layout(fig3, height=280), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-state">No quotations yet</div>', unsafe_allow_html=True)

    section_header("📦", "Recent Purchase Orders")

    po_rows = conn.execute("""
        SELECT po.po_number, v.company_name, po.grand_total, po.status, po.created_at
        FROM purchase_orders po
        JOIN vendors v ON v.id = po.vendor_id
        ORDER BY po.created_at DESC LIMIT 5
    """).fetchall()

    STATUS_KIND = {
        "issued": "blue", "invoiced": "yellow", "acknowledged": "blue",
        "in_transit": "yellow", "completed": "green", "cancelled": "red",
    }

    if po_rows:
        rows_html = "".join(f"""
        <tr>
            <td><span class="mono">{r['po_number']}</span></td>
            <td style="color:#374151;font-weight:500">{r['company_name']}</td>
            <td style="color:#111827;font-weight:600">₹{r['grand_total']:,.2f}</td>
            <td>{badge(r['status'], STATUS_KIND.get(r['status'], 'gray'))}</td>
            <td style="color:#9ca3af;font-size:.76rem">{str(r['created_at'])[:10]}</td>
        </tr>""" for r in po_rows)

        st.markdown(f"""
        <div class="vb-table-wrap">
        <table>
            <thead><tr>
                <th>PO Number</th><th>Vendor</th><th>Amount</th>
                <th>Status</th><th>Date</th>
            </tr></thead>
            <tbody>{rows_html}</tbody>
        </table></div>""", unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-state">No purchase orders yet</div>', unsafe_allow_html=True)

    section_header("🗂️", "Recent Activity")

    act_rows = conn.execute("""
        SELECT al.action, al.module, al.details, al.created_at, u.name
        FROM activity_logs al
        LEFT JOIN users u ON u.id = al.user_id
        ORDER BY al.created_at DESC LIMIT 8
    """).fetchall()

    if act_rows:
        rows_html = "".join(f"""
        <div class="act-row">
            <div class="act-dot"></div>
            <div style="flex:1;min-width:0">
                <div class="act-action">{r['action']}
                    <span class="act-module"> · {r['module']}</span>
                </div>
                <div class="act-detail">{r['details'] or ''}</div>
            </div>
            <div class="act-time">{str(r['created_at'])[5:16]}<br>
                <span style="color:#6c63ff;font-weight:500">{r['name'] or ''}</span>
            </div>
        </div>""" for r in act_rows)
        st.markdown(f'<div class="vb-activity">{rows_html}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-state">No activity yet</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
def _vendor_dashboard(user, conn):
    vendor_row = conn.execute(
        "SELECT id, company_name, status FROM vendors WHERE user_id = ?", (user["id"],)
    ).fetchone()

    if not vendor_row:
        st.warning("Vendor profile not found.")
        return

    vendor_id = vendor_row["id"]

    c1, c2, c3, c4 = st.columns(4)

    open_rfqs = conn.execute("""
        SELECT COUNT(DISTINCT r.id) FROM rfqs r
        JOIN rfq_vendors rv ON rv.rfq_id = r.id
        WHERE rv.vendor_id = ? AND r.status = 'open'
    """, (vendor_id,)).fetchone()[0]

    submitted_q = conn.execute(
        "SELECT COUNT(*) FROM quotations WHERE vendor_id=? AND status='submitted'", (vendor_id,)
    ).fetchone()[0]

    approved_q = conn.execute(
        "SELECT COUNT(*) FROM quotations WHERE vendor_id=? AND status='approved'", (vendor_id,)
    ).fetchone()[0]

    my_pos = conn.execute(
        "SELECT COUNT(*) FROM purchase_orders WHERE vendor_id=?", (vendor_id,)
    ).fetchone()[0]

    with c1:
        st.markdown(stat_card(
            "Open RFQs", open_rfqs, "📋",
            "linear-gradient(90deg,#6c63ff,#8b5cf6)",
            "rgba(108,99,255,0.08)", sub="Assigned to you"
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(stat_card(
            "Submitted Quotes", submitted_q, "💬",
            "linear-gradient(90deg,#f59e0b,#f97316)",
            "rgba(245,158,11,0.08)", sub="Awaiting review"
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(stat_card(
            "Approved Quotes", approved_q, "✅",
            "linear-gradient(90deg,#10b981,#06b6d4)",
            "rgba(16,185,129,0.08)", sub="Won quotations"
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(stat_card(
            "Purchase Orders", my_pos, "📦",
            "linear-gradient(90deg,#8b5cf6,#ec4899)",
            "rgba(139,92,246,0.08)", sub="Total received"
        ), unsafe_allow_html=True)

    st.markdown("<div style='margin-top:1.2rem'></div>", unsafe_allow_html=True)
    left, right = st.columns([3, 2])

    with left:
        section_header("📦", "My Recent Orders")
        po_rows = conn.execute("""
            SELECT po.po_number, r.title, po.grand_total, po.status, po.created_at
            FROM purchase_orders po
            JOIN quotations q ON q.id = po.quotation_id
            JOIN rfqs r ON r.id = q.rfq_id
            WHERE po.vendor_id = ?
            ORDER BY po.created_at DESC LIMIT 5
        """, (vendor_id,)).fetchall()

        STATUS_KIND = {
            "issued": "blue", "invoiced": "yellow", "acknowledged": "blue",
            "in_transit": "yellow", "completed": "green", "cancelled": "red",
        }

        if po_rows:
            rows_html = "".join(f"""
            <tr>
                <td><span class="mono">{r['po_number']}</span></td>
                <td style="color:#374151">{r['title']}</td>
                <td style="color:#111827;font-weight:600">₹{r['grand_total']:,.2f}</td>
                <td>{badge(r['status'], STATUS_KIND.get(r['status'], 'gray'))}</td>
            </tr>""" for r in po_rows)

            st.markdown(f"""
            <div class="vb-table-wrap">
            <table>
                <thead><tr><th>PO</th><th>RFQ</th><th>Amount</th><th>Status</th></tr></thead>
                <tbody>{rows_html}</tbody>
            </table></div>""", unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-state">No purchase orders yet</div>', unsafe_allow_html=True)

    with right:
        section_header("💳", "Invoice Status")
        inv_rows = conn.execute("""
            SELECT i.status, COUNT(*) FROM invoices i
            JOIN purchase_orders po ON po.id = i.po_id
            WHERE po.vendor_id = ? GROUP BY i.status
        """, (vendor_id,)).fetchall()

        if inv_rows:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            labels = [r[0].title() for r in inv_rows]
            values = [r[1] for r in inv_rows]
            colors = ["#6c63ff", "#10b981", "#f59e0b", "#ef4444"]
            fig = go.Figure(go.Pie(
                labels=labels, values=values, hole=0.6,
                marker=dict(colors=colors[:len(labels)], line=dict(color="#ffffff", width=2)),
                textinfo="label+percent",
                textfont=dict(size=10, color="#374151"),
            ))
            fig.update_layout(showlegend=False)
            st.plotly_chart(chart_layout(fig, height=280), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-state">No invoices yet</div>', unsafe_allow_html=True)

    section_header("🗂️", "My Recent Activity")
    act_rows = conn.execute("""
        SELECT action, module, details, created_at
        FROM activity_logs WHERE user_id = ?
        ORDER BY created_at DESC LIMIT 6
    """, (user["id"],)).fetchall()

    if act_rows:
        rows_html = "".join(f"""
        <div class="act-row">
            <div class="act-dot"></div>
            <div style="flex:1;min-width:0">
                <div class="act-action">{r['action']}
                    <span class="act-module"> · {r['module']}</span>
                </div>
                <div class="act-detail">{r['details'] or ''}</div>
            </div>
            <div class="act-time">{str(r['created_at'])[5:16]}</div>
        </div>""" for r in act_rows)
        st.markdown(f'<div class="vb-activity">{rows_html}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-state">No activity yet</div>', unsafe_allow_html=True)