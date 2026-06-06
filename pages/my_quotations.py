import streamlit as st
from database import get_conn

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

* { box-sizing: border-box; }

[data-testid="stAppViewContainer"] { background: #f0f2f8 !important; }
[data-testid="stMain"] { background: #f0f2f8 !important; }
[data-testid="block-container"] {
    padding-top: 1.5rem !important; padding-bottom: 2rem !important;
    padding-left: 2rem !important; padding-right: 2rem !important;
    max-width: 1400px !important;
}

.page-hero {
    background: linear-gradient(135deg, #6c63ff 0%, #8b5cf6 50%, #a78bfa 100%);
    border-radius: 20px; padding: 1.6rem 2rem; margin-bottom: 1.8rem;
    box-shadow: 0 8px 32px rgba(108,99,255,0.3); position: relative; overflow: hidden;
}
.page-hero::before {
    content:''; position:absolute; top:-60px; right:-60px;
    width:220px; height:220px; border-radius:50%;
    background:radial-gradient(circle,rgba(255,255,255,0.15) 0%,transparent 70%);
}
.page-hero-title {
    font-family:'Plus Jakarta Sans',sans-serif; font-size:1.5rem;
    font-weight:800; color:#fff; letter-spacing:-0.02em; position:relative; z-index:1;
}
.page-hero-sub {
    font-size:0.82rem; color:rgba(255,255,255,0.75);
    margin-top:0.3rem; position:relative; z-index:1;
}

.vb-section {
    font-size:0.72rem; font-weight:700; color:#6c63ff;
    letter-spacing:0.12em; text-transform:uppercase;
    display:flex; align-items:center; gap:0.6rem; margin:1.8rem 0 1rem;
}
.vb-section::after {
    content:''; flex:1; height:1px;
    background:linear-gradient(90deg,rgba(108,99,255,0.3),transparent);
}

.stats-grid {
    display:grid; grid-template-columns:repeat(5,1fr); gap:1rem; margin-bottom:1.5rem;
}
.stat-card {
    background:#ffffff; border-radius:16px; padding:1.2rem 1.4rem;
    box-shadow:0 2px 8px rgba(108,99,255,0.07);
    border:1px solid rgba(108,99,255,0.08);
    border-top:3px solid var(--accent,#6c63ff);
}
.stat-label {
    font-size:0.68rem; font-weight:700; color:#9ca3af;
    text-transform:uppercase; letter-spacing:0.09em; margin-bottom:0.5rem;
}
.stat-value {
    font-family:'Plus Jakarta Sans',sans-serif; font-size:2rem;
    font-weight:800; color:var(--val-color,#111827); line-height:1;
}

.vb-table-wrap {
    background:#ffffff; border-radius:16px; overflow:hidden;
    box-shadow:0 2px 8px rgba(108,99,255,0.07);
    border:1px solid rgba(108,99,255,0.08); margin-bottom:1.5rem;
}
.vb-table-wrap table { width:100%; border-collapse:collapse; }
.vb-table-wrap thead tr { background:#fafbff; border-bottom:2px solid #ede9fe; }
.vb-table-wrap thead th {
    padding:0.85rem 1.2rem; text-align:left; color:#6c63ff;
    font-size:0.68rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase;
}
.vb-table-wrap tbody tr { border-bottom:1px solid #f3f4f6; transition:background 0.15s; }
.vb-table-wrap tbody tr:last-child { border-bottom:none; }
.vb-table-wrap tbody tr:hover { background:#fafbff; }
.vb-table-wrap tbody td { padding:0.85rem 1.2rem; font-size:0.83rem; color:#374151; }
.vb-table-wrap .mono {
    font-family:'Courier New',monospace; font-size:0.78rem; color:#6c63ff;
    font-weight:600; background:rgba(108,99,255,0.07); padding:2px 8px; border-radius:6px;
}

.badge {
    display:inline-block; padding:4px 12px; border-radius:20px;
    font-size:0.68rem; font-weight:700; letter-spacing:0.04em;
    text-transform:uppercase; white-space:nowrap;
}
.badge-blue   { background:#dbeafe; color:#1e40af; }
.badge-green  { background:#d1fae5; color:#065f46; }
.badge-red    { background:#fee2e2; color:#991b1b; }
.badge-yellow { background:#fef3c7; color:#92400e; }
.badge-purple { background:#ede9fe; color:#6c63ff; }
.badge-gray   { background:#f3f4f6; color:#6b7280; }

.empty-state {
    background:#fafbff; color:#9ca3af; text-align:center;
    padding:3rem 1rem; border:1px dashed #c7d2fe;
    border-radius:16px; font-size:0.85rem;
}

.stButton > button {
    background:#ffffff !important; border:1px solid #e5e7eb !important;
    border-radius:8px !important; color:#374151 !important;
    font-weight:500 !important; box-shadow:0 1px 3px rgba(0,0,0,0.05) !important;
}
.stButton > button:hover {
    border-color:#6c63ff !important; color:#6c63ff !important;
    box-shadow:0 0 0 3px rgba(108,99,255,0.1) !important;
}
</style>
"""

STATUS_BADGE = {
    "submitted":    ("badge-blue",   "Submitted"),
    "under_review": ("badge-yellow", "Under Review"),
    "approved":     ("badge-green",  "Approved"),
    "rejected":     ("badge-red",    "Rejected"),
    "po_generated": ("badge-purple", "PO Generated"),
}

def _badge(status):
    cls, lbl = STATUS_BADGE.get(status, ("badge-gray", status.capitalize()))
    return f'<span class="badge {cls}">{lbl}</span>'


def show(user):
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown("""
        <div class="page-hero">
            <div class="page-hero-title">💬 My Quotations</div>
            <div class="page-hero-sub">Track all quotations you have submitted across RFQs</div>
        </div>
    """, unsafe_allow_html=True)

    conn = get_conn()
    vendor_row = conn.execute(
        "SELECT id FROM vendors WHERE user_id = ?", (user["id"],)
    ).fetchone()

    if not vendor_row:
        st.error("No vendor profile found for your account.")
        conn.close()
        return

    vendor_id = vendor_row["id"]
    quotations = conn.execute(
        """
        SELECT q.id, r.title AS rfq_title, q.unit_price, q.total_price,
               q.delivery_days, q.status, q.submitted_at, q.rfq_id
        FROM quotations q
        JOIN rfqs r ON r.id = q.rfq_id
        WHERE q.vendor_id = ?
        ORDER BY q.submitted_at DESC
        """,
        (vendor_id,),
    ).fetchall()
    conn.close()

    if not quotations:
        st.markdown('<div class="empty-state">No quotations submitted yet.</div>', unsafe_allow_html=True)
        return

    total_q      = len(quotations)
    submitted    = sum(1 for q in quotations if q["status"] == "submitted")
    approved     = sum(1 for q in quotations if q["status"] == "approved")
    rejected     = sum(1 for q in quotations if q["status"] == "rejected")
    po_generated = sum(1 for q in quotations if q["status"] == "po_generated")

    st.markdown(f"""
    <div class="stats-grid">
        <div class="stat-card" style="--accent:#6c63ff">
            <div class="stat-label">Total</div>
            <div class="stat-value">{total_q}</div>
        </div>
        <div class="stat-card" style="--accent:#3b82f6">
            <div class="stat-label">Submitted</div>
            <div class="stat-value" style="--val-color:#1e40af">{submitted}</div>
        </div>
        <div class="stat-card" style="--accent:#10b981">
            <div class="stat-label">Approved</div>
            <div class="stat-value" style="--val-color:#065f46">{approved}</div>
        </div>
        <div class="stat-card" style="--accent:#ef4444">
            <div class="stat-label">Rejected</div>
            <div class="stat-value" style="--val-color:#991b1b">{rejected}</div>
        </div>
        <div class="stat-card" style="--accent:#8b5cf6">
            <div class="stat-label">PO Generated</div>
            <div class="stat-value" style="--val-color:#6c63ff">{po_generated}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="vb-section">📄 &nbsp;Quotation History</div>', unsafe_allow_html=True)

    rows_html = "".join(f"""
    <tr>
        <td style="font-weight:600;color:#111827">{q['rfq_title']}</td>
        <td><span class="mono">₹{q['unit_price']:,.2f}</span></td>
        <td><span class="mono">₹{q['total_price']:,.2f}</span></td>
        <td style="color:#6b7280">{q['delivery_days']}d</td>
        <td style="color:#9ca3af;font-size:0.76rem">{str(q['submitted_at'])[:10] if q['submitted_at'] else '—'}</td>
        <td>{_badge(q['status'])}</td>
        <td>—</td>
    </tr>
    """ for q in quotations)

    st.markdown(f"""
    <div class="vb-table-wrap">
    <table>
        <thead><tr>
            <th>RFQ Title</th><th>Unit Price</th><th>Total Price</th>
            <th>Delivery</th><th>Submitted</th><th>Status</th><th>Action</th>
        </tr></thead>
        <tbody>{rows_html}</tbody>
    </table></div>
    """, unsafe_allow_html=True)

    for q in quotations:
        if q["status"] == "submitted":
            if st.button(f"Edit — {q['rfq_title']}", key=f"edit_q_{q['id']}"):
                st.session_state.submit_rfq_id = q["rfq_id"]
                st.session_state.current_page = "Submit Quotation"
                st.rerun()