import streamlit as st
from database import get_conn, log_activity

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
[data-testid="stMain"] { background: #f0f2f8 !important; }
[data-testid="block-container"] {
    padding-top: 1.5rem !important; padding-bottom: 2rem !important;
    padding-left: 2rem !important; padding-right: 2rem !important;
    max-width: 1400px !important;
}

::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #e8eaf6; }
::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.35); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(108,99,255,0.6); }

/* Page header */
.page-header {
    background: linear-gradient(135deg, #6c63ff 0%, #8b5cf6 50%, #a78bfa 100%);
    border-radius: 20px; padding: 1.8rem 2.2rem; margin-bottom: 1.8rem;
    position: relative; overflow: hidden;
    box-shadow: 0 8px 32px rgba(108,99,255,0.3);
}
.page-header::before {
    content: ''; position: absolute; top: -60px; right: -60px;
    width: 240px; height: 240px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.page-header::after {
    content: ''; position: absolute; bottom: -50px; left: 25%;
    width: 180px; height: 180px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
    pointer-events: none;
}
.page-title {
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.6rem;
    font-weight: 800; color: #ffffff; letter-spacing: -0.02em;
    position: relative; z-index: 1;
}
.page-sub {
    font-size: 0.82rem; color: rgba(255,255,255,0.75); margin-top: 0.3rem;
    font-weight: 500; position: relative; z-index: 1;
}

/* Section label */
.vb-section {
    font-size: 0.72rem; font-weight: 700; color: #6c63ff;
    letter-spacing: 0.12em; text-transform: uppercase;
    display: flex; align-items: center; gap: 0.6rem; margin: 1.8rem 0 1rem;
}
.vb-section::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(108,99,255,0.3), transparent);
}

/* Badges */
.badge {
    display: inline-block; padding: 4px 12px; border-radius: 20px;
    font-size: 0.68rem; font-weight: 700; letter-spacing: 0.04em;
    text-transform: uppercase; white-space: nowrap;
}
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-yellow { background: #fef3c7; color: #92400e; }
.badge-red    { background: #fee2e2; color: #991b1b; }
.badge-blue   { background: #dbeafe; color: #1e40af; }
.badge-gray   { background: #f3f4f6; color: #6b7280; }

/* Content card */
.vb-content-card {
    background: #ffffff; border-radius: 16px; padding: 1.4rem 1.5rem;
    margin-bottom: 0.6rem;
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
    gap: 0.9rem; margin-top: 0.8rem;
}
.info-label {
    font-size: 0.65rem; font-weight: 700; color: #d1d5db;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.2rem;
}
.info-value { font-size: 0.83rem; color: #374151; font-weight: 500; line-height: 1.4; }

/* Action panels */
.approve-panel {
    background: #f0fdf4; border: 1px solid #bbf7d0;
    border-radius: 12px; padding: 1rem 1.1rem; margin-bottom: 0.5rem;
}
.approve-panel-label {
    font-size: 0.68rem; font-weight: 700; color: #16a34a;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.6rem;
}
.reject-panel {
    background: #fff5f5; border: 1px solid #fecaca;
    border-radius: 12px; padding: 1rem 1.1rem; margin-bottom: 0.5rem;
}
.reject-panel-label {
    font-size: 0.68rem; font-weight: 700; color: #dc2626;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.6rem;
}

/* Remarks box */
.remarks-box {
    border-radius: 10px; padding: 0.9rem 1.1rem; margin-top: 0.8rem;
}
.remarks-box-label {
    font-size: 0.65rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.3rem;
}
.remarks-box-text { font-size: 0.82rem; line-height: 1.5; }

/* Actioned by */
.actioned-by {
    font-size: 0.70rem; color: #9ca3af; margin-top: 0.6rem;
}
.actioned-by-name { color: #6c63ff; font-weight: 600; }

/* Note banner */
.info-banner {
    background: #ede9fe; border-left: 3px solid #6c63ff;
    border-radius: 0 10px 10px 0; padding: 0.75rem 1rem;
    color: #4c1d95; font-size: 0.82rem; margin-top: 0.6rem;
}

/* Empty state */
.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 3rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem;
}

/* Tabs */
div[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: #ede9fe !important; border-radius: 10px !important;
    padding: 4px !important; gap: 2px !important; border: none !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"] {
    border-radius: 8px !important; font-family: 'Inter', sans-serif !important;
    font-size: 0.82rem !important; font-weight: 500 !important;
    color: #6b7280 !important; padding: 0.45rem 1.1rem !important;
    background: transparent !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    color: #ffffff !important;
    box-shadow: 0 2px 10px rgba(108,99,255,0.3) !important;
}

/* Selectbox */
.stSelectbox > div > div {
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; color: #111827 !important;
}
.stSelectbox > label {
    color: #6b7280 !important; font-size: 0.78rem !important; font-weight: 600 !important;
}

/* Inputs */
.stTextArea > div > div > textarea {
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; color: #111827 !important;
    font-family: 'Inter', sans-serif !important; font-size: 0.84rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stTextArea > label {
    color: #6b7280 !important; font-size: 0.78rem !important; font-weight: 600 !important;
}

/* Buttons */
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
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 8px !important; color: #374151 !important;
    font-weight: 500 !important; font-family: 'Inter', sans-serif !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stButton > button:hover {
    border-color: #6c63ff !important; color: #6c63ff !important;
}

div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }
hr { border-color: #f3f4f6 !important; margin: 1rem 0 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""


def _badge_html(status):
    m = {"approved": "green", "rejected": "red", "pending": "yellow"}
    kind = m.get(status.lower(), "gray")
    return f'<span class="badge badge-{kind}">{status.upper()}</span>'


def show(user):
    if user["role"] not in ("manager", "admin"):
        st.warning("Access Denied: Only Managers and Admins can access Approvals.")
        return

    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <div class="page-title">Approval Management</div>
        <div class="page-sub">Review and action pending quotation approvals</div>
    </div>
    """, unsafe_allow_html=True)

    conn = get_conn()
    tab1, tab2 = st.tabs(["Pending", "History"])

    # ── TAB 1: PENDING ───────────────────────────────────────────────────────
    with tab1:
        st.markdown('<div class="vb-section">Awaiting Decision</div>', unsafe_allow_html=True)

        pending = conn.execute("""
            SELECT a.id AS approval_id, a.status AS approval_status, a.actioned_at,
                   q.id AS quotation_id, q.unit_price, q.total_price, q.delivery_days,
                   q.notes AS quotation_notes, q.submitted_at,
                   v.id AS vendor_id, v.company_name AS vendor_name, v.name AS vendor_contact,
                   r.id AS rfq_id, r.title AS rfq_title, r.quantity, r.deadline,
                   u.name AS actioned_by_name
            FROM approvals a
            JOIN quotations q ON a.quotation_id = q.id
            JOIN vendors    v ON q.vendor_id    = v.id
            JOIN rfqs       r ON q.rfq_id       = r.id
            LEFT JOIN users u ON a.approved_by  = u.id
            WHERE a.status = 'pending'
            ORDER BY a.id DESC
        """).fetchall()

        if not pending:
            st.markdown('<div class="empty-state">No pending approvals.</div>', unsafe_allow_html=True)
        else:
            for item in pending:
                vendor_name    = item["vendor_name"]
                vendor_contact = item["vendor_contact"]
                submitted_at   = str(item["submitted_at"])[:10] if item["submitted_at"] else "—"
                rfq_title      = item["rfq_title"]
                total_price    = item["total_price"]
                unit_price     = item["unit_price"]
                delivery_days  = item["delivery_days"]
                quantity       = item["quantity"]
                deadline       = item["deadline"] or "—"

                # Build note HTML as a plain string — no nested st calls
                note_html = ""
                if item["quotation_notes"]:
                    note_html = (
                        f'<div class="info-banner">'
                        f'<strong>Note:</strong> {item["quotation_notes"]}'
                        f'</div>'
                    )

                st.markdown(f"""
                <div class="vb-content-card" style="--left-border:#f59e0b;">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:.8rem;">
                        <div>
                            <div class="card-company-name">{rfq_title}</div>
                            <div class="card-contact-sub">{vendor_name} &nbsp;&middot;&nbsp; Submitted {submitted_at}</div>
                        </div>
                        <span class="badge badge-yellow">PENDING</span>
                    </div>
                    <div class="info-grid">
                        <div>
                            <div class="info-label">Vendor</div>
                            <div class="info-value">{vendor_name}</div>
                            <div class="info-value" style="font-size:.72rem;color:#9ca3af;">{vendor_contact}</div>
                        </div>
                        <div>
                            <div class="info-label">Total Price</div>
                            <div class="info-value" style="font-size:1.1rem;font-weight:700;color:#111827;">
                                &#8377;{total_price:,.2f}
                            </div>
                            <div class="info-value" style="font-size:.72rem;color:#9ca3af;">
                                &#8377;{unit_price} / unit
                            </div>
                        </div>
                        <div>
                            <div class="info-label">Delivery</div>
                            <div class="info-value" style="font-size:1.1rem;font-weight:700;color:#111827;">
                                {delivery_days} days
                            </div>
                            <div class="info-value" style="font-size:.72rem;color:#9ca3af;">
                                Qty: {quantity} &nbsp;&middot;&nbsp; Due: {deadline}
                            </div>
                        </div>
                    </div>
                    {note_html}
                </div>
                """, unsafe_allow_html=True)

                col_approve, col_reject = st.columns(2)

                with col_approve:
                    st.markdown(
                        '<div class="approve-panel">'
                        '<div class="approve-panel-label">Approve</div>',
                        unsafe_allow_html=True,
                    )
                    approve_remarks = st.text_area(
                        "Remarks (optional)",
                        key=f"apr_rem_{item['approval_id']}",
                        height=80,
                        placeholder="e.g. Best value for money",
                    )
                    if st.button("Approve", key=f"apr_btn_{item['approval_id']}", type="primary"):
                        conn.execute(
                            "UPDATE approvals SET status='approved',remarks=?,approved_by=?,actioned_at=datetime('now') WHERE id=?",
                            (approve_remarks.strip(), user["id"], item["approval_id"]),
                        )
                        conn.execute("UPDATE quotations SET status='approved' WHERE id=?", (item["quotation_id"],))
                        conn.execute("UPDATE rfqs SET status='closed' WHERE id=?", (item["rfq_id"],))
                        conn.commit()
                        log_activity(
                            user["id"], "Approved quotation", "Approvals",
                            f"Quotation {item['quotation_id']} from {vendor_name} for RFQ '{rfq_title}'",
                        )
                        st.success(f"Quotation from {vendor_name} approved.")
                        st.rerun()
                    st.markdown("</div>", unsafe_allow_html=True)

                with col_reject:
                    st.markdown(
                        '<div class="reject-panel">'
                        '<div class="reject-panel-label">Reject</div>',
                        unsafe_allow_html=True,
                    )
                    reject_reason = st.text_area(
                        "Reason *",
                        key=f"rej_rem_{item['approval_id']}",
                        height=80,
                        placeholder="e.g. Price exceeds budget",
                    )
                    if st.button("Reject", key=f"rej_btn_{item['approval_id']}"):
                        if not reject_reason.strip():
                            st.warning("Rejection reason is required.")
                        else:
                            conn.execute(
                                "UPDATE approvals SET status='rejected',remarks=?,approved_by=?,actioned_at=datetime('now') WHERE id=?",
                                (reject_reason.strip(), user["id"], item["approval_id"]),
                            )
                            conn.execute(
                                "UPDATE quotations SET status='rejected' WHERE id=?",
                                (item["quotation_id"],),
                            )
                            conn.commit()
                            log_activity(
                                user["id"], "Rejected quotation", "Approvals",
                                f"Quotation {item['quotation_id']} from {vendor_name} — {reject_reason.strip()}",
                            )
                            st.rerun()
                    st.markdown("</div>", unsafe_allow_html=True)

                st.markdown("<hr>", unsafe_allow_html=True)

    # ── TAB 2: HISTORY ───────────────────────────────────────────────────────
    with tab2:
        st.markdown('<div class="vb-section">Approval History</div>', unsafe_allow_html=True)

        status_filter = st.selectbox("Filter", ["All", "approved", "rejected"], key="hist_filter")

        query = """
            SELECT a.id, a.status, a.remarks, a.actioned_at,
                   q.id AS quotation_id, q.unit_price, q.total_price, q.delivery_days, q.submitted_at,
                   v.company_name AS vendor_name, v.name AS vendor_contact,
                   r.title AS rfq_title, r.quantity, r.deadline,
                   u_act.name AS actioned_by_name
            FROM approvals a
            JOIN quotations q     ON a.quotation_id = q.id
            JOIN vendors    v     ON q.vendor_id    = v.id
            JOIN rfqs       r     ON q.rfq_id       = r.id
            LEFT JOIN users u_act ON a.approved_by  = u_act.id
            WHERE a.status != 'pending'
        """
        params = []
        if status_filter != "All":
            query += " AND a.status = ?"
            params.append(status_filter)
        query += " ORDER BY a.actioned_at DESC"

        history = conn.execute(query, params).fetchall()

        if not history:
            st.markdown('<div class="empty-state">No history found.</div>', unsafe_allow_html=True)
        else:
            for item in history:
                is_approved  = item["status"] == "approved"
                border_color = "#10b981" if is_approved else "#ef4444"
                vendor_name  = item["vendor_name"]
                vendor_contact = item["vendor_contact"]
                rfq_title    = item["rfq_title"]
                total_price  = item["total_price"]
                delivery_days = item["delivery_days"]
                actioned_at  = str(item["actioned_at"])[:10] if item["actioned_at"] else "—"
                actioned_by  = item["actioned_by_name"] or "—"

                # Build remarks block as a plain string
                remarks_html = ""
                if item["remarks"]:
                    if is_approved:
                        remarks_html = (
                            '<div class="remarks-box" style="background:#f0fdf4;border:1px solid #bbf7d0;">'
                            '<div class="remarks-box-label" style="color:#16a34a;">Remarks</div>'
                            f'<div class="remarks-box-text" style="color:#15803d;">{item["remarks"]}</div>'
                            '</div>'
                        )
                    else:
                        remarks_html = (
                            '<div class="remarks-box" style="background:#fff5f5;border:1px solid #fecaca;">'
                            '<div class="remarks-box-label" style="color:#dc2626;">Remarks</div>'
                            f'<div class="remarks-box-text" style="color:#dc2626;">{item["remarks"]}</div>'
                            '</div>'
                        )

                st.markdown(f"""
                <div class="vb-content-card" style="--left-border:{border_color};">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:.8rem;">
                        <div>
                            <div class="card-company-name">{rfq_title}</div>
                            <div class="card-contact-sub">{vendor_name} &nbsp;&middot;&nbsp; {actioned_at}</div>
                        </div>
                        {_badge_html(item['status'])}
                    </div>
                    <div class="info-grid">
                        <div>
                            <div class="info-label">Vendor</div>
                            <div class="info-value">{vendor_name}</div>
                            <div class="info-value" style="font-size:.72rem;color:#9ca3af;">{vendor_contact}</div>
                        </div>
                        <div>
                            <div class="info-label">Total</div>
                            <div class="info-value" style="font-size:1.1rem;font-weight:700;color:#111827;">
                                &#8377;{total_price:,.2f}
                            </div>
                        </div>
                        <div>
                            <div class="info-label">Delivery</div>
                            <div class="info-value">{delivery_days} days</div>
                        </div>
                    </div>
                    {remarks_html}
                    <div class="actioned-by">
                        Actioned by <span class="actioned-by-name">{actioned_by}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    conn.close()