import streamlit as st
import pandas as pd
import os
import json
import requests
from database import get_conn, log_activity
from dotenv import load_dotenv

from pathlib import Path
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL   = "llama-3.1-8b-instant"
GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"

# ── Shared VendorBridge CSS (mirrors dashboard) ───────────────────────────────
VENDORBRIDGE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

* { box-sizing: border-box; }
html, body { font-family: 'Inter', sans-serif; }

#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
header    { visibility: hidden; }
[data-testid="stSidebarNav"] { display: none !important; }

[data-testid="stAppViewContainer"] { background: #f0f2f8 !important; min-height: 100vh; }
[data-testid="stMain"]             { background: #f0f2f8 !important; }
[data-testid="block-container"] {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 1400px !important;
}

::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #e8eaf6; }
::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.35); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(108,99,255,0.6); }

/* ── Page header ── */
.page-header {
    background: linear-gradient(135deg, #6c63ff 0%, #8b5cf6 50%, #a78bfa 100%);
    border-radius: 20px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.8rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(108,99,255,0.3);
}
.page-header::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 240px; height: 240px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.page-header-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.6rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
    position: relative; z-index: 1;
}
.page-header-sub {
    font-size: 0.82rem;
    color: rgba(255,255,255,0.75);
    margin-top: 0.35rem;
    position: relative; z-index: 1;
}

/* ── Section header ── */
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

/* ── Badges ── */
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

/* ── Table ── */
.vb-table-wrap {
    background: #ffffff;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
    margin-bottom: 1.5rem;
}
.vb-table-wrap table { width: 100%; border-collapse: collapse; }
.vb-table-wrap thead tr { background: #fafbff; border-bottom: 2px solid #ede9fe; }
.vb-table-wrap thead th {
    padding: 0.85rem 1.2rem;
    text-align: left;
    color: #6c63ff;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.vb-table-wrap tbody tr { border-bottom: 1px solid #f3f4f6; transition: background 0.15s; }
.vb-table-wrap tbody tr:last-child { border-bottom: none; }
.vb-table-wrap tbody tr:hover { background: #fafbff; }
.vb-table-wrap tbody td { padding: 0.85rem 1.2rem; font-size: 0.83rem; color: #374151; }
.vb-table-wrap .mono {
    font-family: 'Courier New', monospace;
    font-size: 0.78rem; color: #6c63ff; font-weight: 600;
    background: rgba(108,99,255,0.07);
    padding: 2px 8px; border-radius: 6px;
}
.vb-table-wrap tr.row-ai-best td { background: #f5f3ff; color: #4c1d95; font-weight: 600; }
.vb-table-wrap tr.row-cheapest td { background: #f0fdf4; }
.vb-table-wrap tr.row-fastest td  { background: #eff6ff; }

/* ── AI Recommendation card ── */
.ai-rec-card {
    background: #ffffff;
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.08);
    border: 1px solid rgba(108,99,255,0.12);
    border-left: 4px solid #6c63ff;
    position: relative;
    overflow: hidden;
}
.ai-rec-card::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 160px; height: 160px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(108,99,255,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.ai-rec-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(108,99,255,0.08);
    border: 1px solid rgba(108,99,255,0.2);
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.68rem;
    font-weight: 700;
    color: #6c63ff;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.9rem;
}
.ai-rec-pill .dot {
    width: 6px; height: 6px;
    background: #6c63ff;
    border-radius: 50%;
    animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
    0%,100% { opacity: 1; transform: scale(1); }
    50%      { opacity: 0.35; transform: scale(0.7); }
}
.ai-rec-vendor {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.25rem;
    font-weight: 800;
    color: #111827;
    margin-bottom: 0.6rem;
}
.ai-rec-vendor span { color: #6c63ff; }
.ai-rec-reason {
    font-size: 0.84rem;
    color: #6b7280;
    line-height: 1.7;
    margin-bottom: 1rem;
}
.ai-chips { display: flex; gap: 10px; flex-wrap: wrap; }
.ai-chip {
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 5px 12px;
    font-size: 0.73rem;
    color: #6b7280;
    font-family: 'Courier New', monospace;
}
.ai-chip b { color: #111827; }
.ai-error-box {
    background: #fff5f5;
    border: 1px solid #fecaca;
    border-left: 4px solid #ef4444;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    color: #991b1b;
    font-size: 0.83rem;
    margin-bottom: 1.2rem;
}

/* ── Content card (RFQ info) ── */
.vb-info-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
}
.vb-info-card .info-label {
    font-size: 0.65rem;
    font-weight: 700;
    color: #d1d5db;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.2rem;
}
.vb-info-card .info-value {
    font-size: 0.84rem;
    color: #374151;
    font-weight: 500;
}

/* ── Empty / info states ── */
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
.success-banner {
    background: #d1fae5; border-left: 3px solid #10b981;
    border-radius: 0 10px 10px 0; padding: 0.8rem 1.1rem;
    color: #065f46; font-size: 0.83rem; margin-bottom: 1rem;
}

/* ── Table legend ── */
.table-legend {
    display: flex; gap: 1.2rem; flex-wrap: wrap;
    margin-top: 0.5rem; margin-bottom: 1rem;
    font-size: 0.73rem; color: #6b7280;
}
.legend-dot {
    display: inline-block;
    width: 10px; height: 10px;
    border-radius: 3px;
    margin-right: 5px;
    vertical-align: middle;
}

/* ── Streamlit overrides ── */
.stButton > button {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important;
    color: #374151 !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stButton > button:hover {
    border-color: #6c63ff !important;
    color: #6c63ff !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.1) !important;
}
button[kind="primary"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important;
    border-radius: 8px !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 4px 15px rgba(108,99,255,0.35) !important;
}
button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(108,99,255,0.45) !important;
}
.stSelectbox > div > div {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important;
    color: #111827 !important;
}
.stSelectbox > label, .stRadio > label {
    color: #6b7280 !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
}
div[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: #ede9fe !important;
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
    color: #6b7280 !important;
    padding: 0.45rem 1.1rem !important;
    background: transparent !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    color: #ffffff !important;
    box-shadow: 0 2px 10px rgba(108,99,255,0.3) !important;
}
div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }
hr { border-color: #f3f4f6 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""


# ── Helpers ───────────────────────────────────────────────────────────────────
def _badge(text, kind="gray"):
    return f'<span class="badge badge-{kind}">{text}</span>'


def _status_badge(status):
    mapping = {
        "submitted":    "blue",
        "approved":     "green",
        "rejected":     "red",
        "po_generated": "purple",
    }
    return _badge(status.replace("_", " "), mapping.get(status.lower(), "gray"))


def _section(title):
    st.markdown(f'<div class="vb-section">{title}</div>', unsafe_allow_html=True)


# ── Groq AI ───────────────────────────────────────────────────────────────────
def _call_groq(rfq: dict, quotations: list[dict]) -> dict | None:
    if not GROQ_API_KEY:
        return {"error": "GROQ_API_KEY not set in .env"}

    q_text = "\n".join([
        f"- Vendor: {q['vendor_name']} | Unit: Rs{q['unit_price']} | "
        f"Total: Rs{q['total_price']} | Delivery: {q['delivery_days']} days | "
        f"Notes: {q['notes'] or 'none'}"
        for q in quotations
    ])

    prompt = f"""You are a procurement analyst AI. Analyze these quotations for an RFQ and pick the best one.

RFQ: {rfq['title']}
Description: {rfq['description'] or 'N/A'}
Quantity: {rfq['quantity']}
Deadline: {rfq['deadline']}

Quotations:
{q_text}

Reply ONLY with a JSON object, no markdown, no explanation outside JSON:
{{
  "best_vendor": "<vendor name>",
  "score": "<score like 9.2/10>",
  "reason": "<2-3 sentence explanation why this is the best choice>",
  "price_rank": "<e.g. 1st lowest>",
  "delivery_rank": "<e.g. 2nd fastest>"
}}"""

    try:
        resp = requests.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": GROQ_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 300,
            },
            timeout=15,
        )
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"].strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except requests.exceptions.HTTPError as e:
        return {"error": f"Groq API error: {e.response.status_code} — {e.response.text[:200]}"}
    except Exception as e:
        return {"error": str(e)}


def _render_ai_card(result: dict, quotations: list[dict]):
    if "error" in result:
        st.markdown(
            f'<div class="ai-error-box">AI Suggestion unavailable: {result["error"]}</div>',
            unsafe_allow_html=True,
        )
        return

    vendor  = result.get("best_vendor", "—")
    score   = result.get("score", "—")
    reason  = result.get("reason", "—")
    p_rank  = result.get("price_rank", "—")
    d_rank  = result.get("delivery_rank", "—")

    match       = next((q for q in quotations if q["vendor_name"] == vendor), None)
    price_chip  = f"Rs {match['total_price']:,.0f}" if match else "—"
    del_chip    = f"{match['delivery_days']} days" if match else "—"

    st.markdown(f"""
<div class="ai-rec-card">
  <div class="ai-rec-pill"><span class="dot"></span>AI Recommendation &nbsp;·&nbsp; {GROQ_MODEL}</div>
  <div class="ai-rec-vendor">Best Quotation: <span>{vendor}</span></div>
  <div class="ai-rec-reason">{reason}</div>
  <div class="ai-chips">
    <div class="ai-chip">Score <b>{score}</b></div>
    <div class="ai-chip">Total <b>{price_chip}</b></div>
    <div class="ai-chip">Delivery <b>{del_chip}</b></div>
    <div class="ai-chip">Price rank <b>{p_rank}</b></div>
    <div class="ai-chip">Speed rank <b>{d_rank}</b></div>
  </div>
</div>
""", unsafe_allow_html=True)


# ── Main page ──────────────────────────────────────────────────────────────────
def show(user):
    if user["role"] not in ("procurement_officer", "admin"):
        st.warning("Access Denied.")
        return

    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <div class="page-header-title">Quotation Comparison</div>
        <div class="page-header-sub">Compare vendor quotations and send the best one for manager approval</div>
    </div>
    """, unsafe_allow_html=True)

    conn = get_conn()

    # ── Select RFQ ───────────────────────────────────────────────────────────
    _section("Select RFQ")

    rfqs = conn.execute(
        """SELECT r.id, r.title, r.status, u.name as creator_name
           FROM rfqs r
           LEFT JOIN users u ON r.created_by = u.id
           ORDER BY r.created_at DESC"""
    ).fetchall()

    if not rfqs:
        st.markdown('<div class="empty-state">No RFQs found.</div>', unsafe_allow_html=True)
        conn.close()
        return

    rfq_options = {
        f"{r['title']}  [{r['status'].upper()}]  — by {r['creator_name']}": r["id"]
        for r in rfqs
    }
    selected_label  = st.selectbox("Choose RFQ", options=list(rfq_options.keys()))
    selected_rfq_id = rfq_options[selected_label]
    selected_rfq    = conn.execute("SELECT * FROM rfqs WHERE id = ?", (selected_rfq_id,)).fetchone()

    st.markdown(f"""
    <div class="vb-info-card">
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;">
            <div>
                <div class="info-label">Description</div>
                <div class="info-value">{selected_rfq['description'] or 'N/A'}</div>
            </div>
            <div>
                <div class="info-label">Quantity</div>
                <div class="info-value">{selected_rfq['quantity']}</div>
            </div>
            <div>
                <div class="info-label">Deadline</div>
                <div class="info-value">{selected_rfq['deadline']}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Fetch quotations ─────────────────────────────────────────────────────
    quotations = conn.execute(
        """SELECT q.id, q.unit_price, q.total_price, q.delivery_days, q.notes, q.status,
                  v.company_name as vendor_name, v.name as vendor_contact
           FROM quotations q
           JOIN vendors v ON q.vendor_id = v.id
           WHERE q.rfq_id = ?
           ORDER BY q.total_price ASC""",
        (selected_rfq_id,),
    ).fetchall()

    if not quotations:
        st.markdown(
            '<div class="empty-state">No quotations received yet for this RFQ.</div>',
            unsafe_allow_html=True,
        )
        conn.close()
        return

    q_list = [dict(q) for q in quotations]

    # ── AI Suggestion ────────────────────────────────────────────────────────
    _section("AI Suggestion")

    col_caption, col_btn = st.columns([4, 1])
    with col_caption:
        st.caption(f"Powered by Groq · {GROQ_MODEL} · auto-analyzes all quotations")
    with col_btn:
        refresh = st.button("Re-analyze", key="refresh_ai")

    cache_key = f"ai_suggestion_{selected_rfq_id}"
    if refresh or cache_key not in st.session_state:
        with st.spinner("Analyzing quotations with Groq AI..."):
            st.session_state[cache_key] = _call_groq(dict(selected_rfq), q_list)

    _render_ai_card(st.session_state[cache_key], q_list)

    # ── Comparison Table ─────────────────────────────────────────────────────
    _section("Quotation Comparison Table")

    sort_by = st.radio(
        "Sort by",
        ["Price — Low to High", "Delivery — Fast to Slow"],
        horizontal=True,
    )

    ai_best = None
    if cache_key in st.session_state and "best_vendor" in st.session_state[cache_key]:
        ai_best = st.session_state[cache_key]["best_vendor"]

    rows = []
    for q in q_list:
        rows.append({
            "id":              q["id"],
            "Vendor":          q["vendor_name"],
            "Contact":         q["vendor_contact"],
            "Unit Price (Rs)": q["unit_price"],
            "Total Price (Rs)":q["total_price"],
            "Delivery (Days)": q["delivery_days"],
            "Notes":           q["notes"] or "",
            "Status":          q["status"],
            "_is_ai_best":     q["vendor_name"] == ai_best,
        })

    df = pd.DataFrame(rows)

    if sort_by == "Price — Low to High":
        df = df.sort_values(["_is_ai_best", "Total Price (Rs)"], ascending=[False, True])
    else:
        df = df.sort_values(["_is_ai_best", "Delivery (Days)"], ascending=[False, True])

    min_price    = df["Total Price (Rs)"].min()
    min_delivery = df["Delivery (Days)"].min()

    # Build HTML table with row-level classes
    rows_html = ""
    for _, row in df.iterrows():
        row_class = ""
        if row["_is_ai_best"]:
            row_class = "row-ai-best"
        elif row["Total Price (Rs)"] == min_price:
            row_class = "row-cheapest"
        elif row["Delivery (Days)"] == min_delivery:
            row_class = "row-fastest"

        rows_html += f"""
        <tr class="{row_class}">
            <td style="font-weight:600;color:#111827;">{row['Vendor']}</td>
            <td style="color:#6b7280;font-size:.78rem;">{row['Contact']}</td>
            <td><span class="mono">Rs {row['Unit Price (Rs)']:,.2f}</span></td>
            <td><span class="mono">Rs {row['Total Price (Rs)']:,.2f}</span></td>
            <td><span class="mono">{row['Delivery (Days)']} days</span></td>
            <td style="font-size:.78rem;color:#9ca3af;">{row['Notes']}</td>
            <td>{_status_badge(row['Status'])}</td>
        </tr>"""

    st.markdown(f"""
    <div class="vb-table-wrap">
    <table>
        <thead><tr>
            <th>Vendor</th>
            <th>Contact</th>
            <th>Unit Price</th>
            <th>Total Price</th>
            <th>Delivery</th>
            <th>Notes</th>
            <th>Status</th>
        </tr></thead>
        <tbody>{rows_html}</tbody>
    </table>
    </div>
    <div class="table-legend">
        <span><span class="legend-dot" style="background:#ede9fe;border:1px solid #c4b5fd;"></span>AI Recommended</span>
        <span><span class="legend-dot" style="background:#d1fae5;border:1px solid #6ee7b7;"></span>Lowest Price</span>
        <span><span class="legend-dot" style="background:#dbeafe;border:1px solid #93c5fd;"></span>Fastest Delivery</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Send for Approval ────────────────────────────────────────────────────
    _section("Send for Approval")

    existing_approval = conn.execute(
        """SELECT a.id, a.status FROM approvals a
           JOIN quotations q ON a.quotation_id = q.id
           WHERE q.rfq_id = ? AND a.status = 'pending'""",
        (selected_rfq_id,),
    ).fetchone()

    if existing_approval:
        st.markdown(
            '<div class="info-banner">A pending approval already exists for this RFQ. '
            'Please wait for the manager to review.</div>',
            unsafe_allow_html=True,
        )
    elif selected_rfq["status"] == "closed":
        st.markdown(
            '<div class="success-banner">This RFQ has already been closed / approved.</div>',
            unsafe_allow_html=True,
        )
    else:
        radio_options = [
            f"[ID:{q['id']}]  {q['vendor_name']}  —  Rs {q['total_price']:,.2f} total  |  "
            f"{q['delivery_days']} days"
            for q in q_list
        ]

        default_idx = 0
        if ai_best:
            for i, q in enumerate(q_list):
                if q["vendor_name"] == ai_best:
                    default_idx = i
                    break

        selected_option = st.radio(
            "Select quotation to send for approval:",
            radio_options,
            index=default_idx,
        )

        if selected_option:
            selected_index        = radio_options.index(selected_option)
            selected_quotation_id = q_list[selected_index]["id"]
            selected_vendor       = q_list[selected_index]["vendor_name"]

            if selected_vendor == ai_best:
                st.markdown(
                    '<div class="success-banner">This matches the AI recommendation.</div>',
                    unsafe_allow_html=True,
                )

            if st.button("Send For Approval", type="primary"):
                conn.execute(
                    "INSERT INTO approvals (quotation_id, approved_by, status) VALUES (?, ?, 'pending')",
                    (selected_quotation_id, user["id"]),
                )
                conn.commit()
                log_activity(
                    user["id"],
                    "Sent for approval",
                    "Quotations",
                    f"Quotation ID {selected_quotation_id} ({selected_vendor}) — RFQ: '{selected_rfq['title']}'",
                )
                st.success(f"Quotation from {selected_vendor} sent for manager approval.")
                st.rerun()

    conn.close()