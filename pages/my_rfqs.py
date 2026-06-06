import streamlit as st
from database import get_conn

# Reuse dashboard light theme CSS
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

.vb-table-wrap {
    background:#ffffff; border-radius:16px; overflow:hidden;
    box-shadow:0 2px 8px rgba(108,99,255,0.07);
    border:1px solid rgba(108,99,255,0.08); margin-bottom:1.5rem;
}
.vb-table-wrap table { width:100%; border-collapse:collapse; }
.vb-table-wrap thead tr {
    background:#fafbff; border-bottom:2px solid #ede9fe;
}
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
.badge-green  { background:#d1fae5; color:#065f46; }
.badge-red    { background:#fee2e2; color:#991b1b; }
.badge-yellow { background:#fef3c7; color:#92400e; }
.badge-gray   { background:#f3f4f6; color:#6b7280; }

.detail-card {
    background:#ffffff; border:1px solid rgba(108,99,255,0.1);
    border-radius:16px; padding:1.5rem 1.8rem;
    box-shadow:0 2px 8px rgba(108,99,255,0.07);
}
.detail-grid {
    display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; margin-top:14px;
}
.field-label {
    font-size:0.65rem; font-weight:700; color:#9ca3af;
    text-transform:uppercase; letter-spacing:0.08em; margin-bottom:4px;
}
.field-value { font-size:0.9rem; color:#111827; font-weight:500; }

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
button[kind="primary"] {
    background:linear-gradient(135deg,#6c63ff,#8b5cf6) !important;
    border:none !important; color:#fff !important; font-weight:600 !important;
    box-shadow:0 4px 15px rgba(108,99,255,0.35) !important;
}
</style>
"""

def _status_badge(status):
    m = {"open": "badge-green", "closed": "badge-red", "cancelled": "badge-yellow"}
    cls = m.get(status.lower(), "badge-gray")
    return f'<span class="badge {cls}">{status.upper()}</span>'


def show(user):
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown("""
        <div class="page-hero">
            <div class="page-hero-title">📋 My RFQs</div>
            <div class="page-hero-sub">RFQs assigned to you by the procurement team</div>
        </div>
    """, unsafe_allow_html=True)

    conn = get_conn()
    vendor_row = conn.execute(
        "SELECT id FROM vendors WHERE user_id = ?", (user["id"],)
    ).fetchone()

    if not vendor_row:
        st.error("No vendor profile found. Please contact the admin.")
        conn.close()
        return

    vendor_id = vendor_row["id"]
    rfqs = conn.execute(
        """
        SELECT r.id, r.title, r.description, r.quantity, r.deadline, r.status
        FROM rfqs r
        JOIN rfq_vendors rv ON rv.rfq_id = r.id
        WHERE rv.vendor_id = ?
        ORDER BY r.created_at DESC
        """,
        (vendor_id,),
    ).fetchall()
    conn.close()

    if not rfqs:
        st.markdown('<div class="empty-state">No RFQs have been assigned to you yet.</div>', unsafe_allow_html=True)
        return

    if "selected_rfq_id" not in st.session_state:
        st.session_state.selected_rfq_id = None

    st.markdown('<div class="vb-section">📋 &nbsp;Assigned RFQs</div>', unsafe_allow_html=True)

    rows_html = "".join(f"""
    <tr>
        <td style="font-weight:600;color:#111827">{r['title']}</td>
        <td style="color:#6b7280;font-size:0.78rem">{(r['description'] or '')[:55]}{'…' if len(r['description'] or '') > 55 else ''}</td>
        <td><span class="mono">{r['quantity']}</span></td>
        <td style="color:#6b7280;font-size:0.78rem">{r['deadline'] or '—'}</td>
        <td>{_status_badge(r['status'])}</td>
        <td>—</td>
    </tr>
    """ for r in rfqs)

    st.markdown(f"""
    <div class="vb-table-wrap">
    <table>
        <thead><tr>
            <th>Title</th><th>Description</th><th>Qty</th>
            <th>Deadline</th><th>Status</th><th>Action</th>
        </tr></thead>
        <tbody>{rows_html}</tbody>
    </table></div>
    """, unsafe_allow_html=True)

    # View buttons
    cols = st.columns([2.5, 3, 1, 1.5, 1.2, 1])
    for r in rfqs:
        if cols[5].button("View", key=f"view_rfq_{r['id']}"):
            st.session_state.selected_rfq_id = r["id"]

    # ── Detail panel ──────────────────────────────────────────────────────────
    if st.session_state.selected_rfq_id:
        selected = next((r for r in rfqs if r["id"] == st.session_state.selected_rfq_id), None)
        if not selected:
            st.session_state.selected_rfq_id = None
            st.rerun()

        st.markdown('<div class="vb-section">🔍 &nbsp;RFQ Detail</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="detail-card">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.1rem;
                            font-weight:700;color:#111827;">{selected['title']}</div>
                {_status_badge(selected['status'])}
            </div>
            <div style="font-size:0.83rem;color:#6b7280;margin-bottom:16px;">
                {selected['description'] or '—'}
            </div>
            <div class="detail-grid">
                <div><div class="field-label">Quantity</div>
                     <div class="field-value">{selected['quantity']}</div></div>
                <div><div class="field-label">Deadline</div>
                     <div class="field-value">{selected['deadline'] or '—'}</div></div>
                <div><div class="field-label">Status</div>
                     <div class="field-value">{selected['status'].upper()}</div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

        if selected["status"] == "open":
            if st.button("Submit Quotation", type="primary"):
                st.session_state.submit_rfq_id = selected["id"]
                st.session_state.current_page = "Submit Quotation"
                st.rerun()
        else:
            st.info("This RFQ is closed. Quotation submission is no longer available.")

        if st.button("Close", key="close_rfq_detail"):
            st.session_state.selected_rfq_id = None
            st.rerun()