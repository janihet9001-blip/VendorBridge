import streamlit as st
from database import get_conn, log_activity

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');
.page-title  { font-family:'DM Sans',sans-serif; font-size:26px; font-weight:700; color:#fff; margin:0 0 4px; letter-spacing:-0.5px; }
.page-sub    { font-family:'DM Sans',sans-serif; font-size:13px; color:rgba(255,255,255,0.35); margin-bottom:24px; }
.sec-label   { font-family:'JetBrains Mono',monospace; font-size:10px; font-weight:700; letter-spacing:1.8px; color:rgba(255,255,255,0.3); text-transform:uppercase; margin:28px 0 14px; display:flex; align-items:center; gap:10px; }
.sec-label::after { content:''; flex:1; height:1px; background:rgba(255,255,255,0.05); }
.mono        { font-family:'JetBrains Mono',monospace; font-size:12px; }
.badge { display:inline-flex; align-items:center; padding:3px 9px; border-radius:20px; font-family:'JetBrains Mono',monospace; font-size:10px; font-weight:700; letter-spacing:.5px; text-transform:uppercase; }
.badge-green  { background:rgba(16,185,129,.12);  color:#10b981; border:1px solid rgba(16,185,129,.2); }
.badge-red    { background:rgba(239,68,68,.12);   color:#ef4444; border:1px solid rgba(239,68,68,.2); }
.badge-amber  { background:rgba(245,158,11,.12);  color:#f59e0b; border:1px solid rgba(245,158,11,.2); }
.badge-blue   { background:rgba(99,102,241,.12);  color:#818cf8; border:1px solid rgba(99,102,241,.2); }
.badge-purple { background:rgba(139,92,246,.12);  color:#a78bfa; border:1px solid rgba(139,92,246,.2); }
.info-bar    { background:#0F1623; border:1px solid rgba(255,255,255,.06); border-radius:10px; padding:12px 16px; display:flex; gap:24px; margin-bottom:24px; font-family:'DM Sans',sans-serif; }
.info-item   { display:flex; flex-direction:column; gap:2px; }
.info-key    { font-family:'JetBrains Mono',monospace; font-size:10px; color:rgba(255,255,255,.3); text-transform:uppercase; letter-spacing:1px; }
.info-val    { font-size:14px; font-weight:600; color:#fff; }
.detail-card { background:#0F1623; border:1px solid rgba(255,255,255,.08); border-radius:12px; padding:22px 24px; margin-bottom:20px; }
.detail-grid { display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; margin-top:14px; }
.field-label { font-family:'JetBrains Mono',monospace; font-size:10px; color:rgba(255,255,255,.3); text-transform:uppercase; letter-spacing:1px; margin-bottom:4px; }
.field-value { font-family:'DM Sans',sans-serif; font-size:14px; color:rgba(255,255,255,.85); font-weight:500; }
.total-box   { background:rgba(99,102,241,.08); border:1px solid rgba(99,102,241,.2); border-radius:10px; padding:14px 18px; margin:12px 0; display:flex; align-items:center; justify-content:space-between; }
.total-label { font-family:'JetBrains Mono',monospace; font-size:10px; color:rgba(99,102,241,.7); text-transform:uppercase; letter-spacing:1px; }
.total-val   { font-family:'JetBrains Mono',monospace; font-size:20px; font-weight:700; color:#818cf8; }
.locked-box  { background:rgba(239,68,68,.07); border:1px solid rgba(239,68,68,.15); border-radius:8px; padding:12px 16px; font-family:'DM Sans',sans-serif; font-size:13px; color:rgba(239,68,68,.8); }
.empty-state { color:rgba(255,255,255,.25); font-family:'DM Sans',sans-serif; font-size:13px; padding:32px 0; text-align:center; }
</style>
"""

def _status_badge(status):
    m = {
        "submitted":    "badge-blue",
        "approved":     "badge-green",
        "rejected":     "badge-red",
        "po_generated": "badge-purple",
    }
    cls = m.get(status.lower(), "badge-amber")
    return f'<span class="badge {cls}">{status.upper()}</span>'


def show(user):
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="page-title">Submit Quotation</div>'
        '<div class="page-sub">Respond to open RFQs assigned to your account</div>',
        unsafe_allow_html=True,
    )

    conn = get_conn()

    vendor_row = conn.execute(
        "SELECT id, company_name FROM vendors WHERE user_id = ?", (user["id"],)
    ).fetchone()

    if not vendor_row:
        st.error("No vendor profile found. Please contact the admin.")
        conn.close()
        return

    vendor_id = vendor_row["id"]

    open_rfqs = conn.execute(
        """
        SELECT r.id, r.title, r.quantity, r.deadline
        FROM rfqs r
        JOIN rfq_vendors rv ON rv.rfq_id = r.id
        WHERE rv.vendor_id = ? AND r.status = 'open'
        ORDER BY r.deadline ASC
        """,
        (vendor_id,),
    ).fetchall()

    if not open_rfqs:
        st.markdown('<div class="empty-state">No open RFQs are assigned to you at this time.</div>', unsafe_allow_html=True)
        conn.close()
        return

    # ── RFQ selector ──────────────────────────────────────────────────────────
    st.markdown('<div class="sec-label">Select RFQ</div>', unsafe_allow_html=True)

    rfq_titles   = [r["title"] for r in open_rfqs]
    pre_selected = st.session_state.get("submit_rfq_id")
    default_idx  = 0
    if pre_selected:
        pre_title = next((r["title"] for r in open_rfqs if r["id"] == pre_selected), None)
        if pre_title and pre_title in rfq_titles:
            default_idx = rfq_titles.index(pre_title)

    selected_title = st.selectbox("RFQ", rfq_titles, index=default_idx, label_visibility="collapsed")
    selected_rfq   = next(r for r in open_rfqs if r["title"] == selected_title)
    rfq_id   = selected_rfq["id"]
    quantity = selected_rfq["quantity"]

    st.markdown(f"""
    <div class="info-bar">
        <div class="info-item"><div class="info-key">RFQ</div><div class="info-val">{selected_rfq['title']}</div></div>
        <div class="info-item"><div class="info-key">Quantity</div><div class="info-val">{quantity}</div></div>
        <div class="info-item"><div class="info-key">Deadline</div><div class="info-val">{selected_rfq['deadline'] or '—'}</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Check existing quotation ──────────────────────────────────────────────
    existing = conn.execute(
        """
        SELECT id, unit_price, delivery_days, notes, status, created_at
        FROM quotations WHERE rfq_id = ? AND vendor_id = ?
        """,
        (rfq_id, vendor_id),
    ).fetchone()

    # ══════════════════════════════════════════════════════════════════════════
    # CASE A – Quotation exists
    # ══════════════════════════════════════════════════════════════════════════
    if existing:
        q_id        = existing["id"]
        q_status    = existing["status"]
        unit_price  = existing["unit_price"]
        total_price = unit_price * quantity

        st.markdown('<div class="sec-label">Existing Quotation</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="detail-card">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
                <div style="font-family:'DM Sans',sans-serif;font-size:15px;font-weight:600;color:#fff;">Quotation #{q_id}</div>
                {_status_badge(q_status)}
            </div>
            <div class="detail-grid">
                <div><div class="field-label">Unit Price</div><div class="field-value">₹ {unit_price:,.2f}</div></div>
                <div><div class="field-label">Total Price</div><div class="field-value">₹ {total_price:,.2f}</div></div>
                <div><div class="field-label">Delivery Days</div><div class="field-value">{existing['delivery_days']}</div></div>
                <div><div class="field-label">Notes</div><div class="field-value">{existing['notes'] or '—'}</div></div>
                <div><div class="field-label">Submitted On</div><div class="field-value">{str(existing['created_at'])[:10]}</div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if q_status == "submitted":
            st.markdown('<div class="sec-label">Edit Quotation</div>', unsafe_allow_html=True)
            with st.form("edit_quotation_form"):
                c1, c2 = st.columns(2)
                new_unit_price    = c1.number_input("Unit Price (₹)", min_value=0.01, value=float(unit_price), step=0.01, format="%.2f")
                new_delivery_days = c2.number_input("Delivery Days", min_value=1, value=int(existing["delivery_days"]), step=1)
                new_notes = st.text_area("Notes / Terms", value=existing["notes"] or "", height=90)

                new_total = new_unit_price * quantity
                st.markdown(f"""
                <div class="total-box">
                    <div class="total-label">Live Total Price</div>
                    <div class="total-val">₹ {new_total:,.2f}</div>
                </div>
                """, unsafe_allow_html=True)

                submitted = st.form_submit_button("Update Quotation", type="primary")

            if submitted:
                conn.execute(
                    "UPDATE quotations SET unit_price=?, delivery_days=?, notes=? WHERE id=?",
                    (new_unit_price, new_delivery_days, new_notes, q_id),
                )
                conn.commit()
                log_activity(user["id"], "QUOTATION_UPDATED", f"Updated quotation #{q_id} for RFQ #{rfq_id}")
                st.success("Quotation updated successfully.")
                st.rerun()
        else:
            st.markdown('<div class="locked-box">This quotation has been reviewed and can no longer be edited.</div>', unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # CASE B – New quotation
    # ══════════════════════════════════════════════════════════════════════════
    else:
        st.markdown('<div class="sec-label">New Quotation</div>', unsafe_allow_html=True)
        with st.form("submit_quotation_form"):
            c1, c2 = st.columns(2)
            unit_price_input    = c1.number_input("Unit Price (₹)", min_value=0.01, step=0.01, format="%.2f", value=100.00)
            delivery_days_input = c2.number_input("Delivery Days", min_value=1, step=1, value=7)
            notes_input = st.text_area("Notes / Terms", placeholder="Warranty, payment terms, delivery conditions…", height=90)

            live_total = unit_price_input * quantity
            st.markdown(f"""
            <div class="total-box">
                <div class="total-label">Estimated Total &nbsp;({unit_price_input:,.2f} × {quantity})</div>
                <div class="total-val">₹ {live_total:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)

            submit_btn = st.form_submit_button("Submit Quotation", type="primary")

        if submit_btn:
            conn.execute(
                """
                INSERT INTO quotations (rfq_id, vendor_id, unit_price, total_price, delivery_days, notes, status)
                VALUES (?, ?, ?, ?, ?, ?, 'submitted')
                """,
                (rfq_id, vendor_id, unit_price_input, live_total, delivery_days_input, notes_input),
            )
            conn.commit()
            log_activity(user["id"], "QUOTATION_SUBMITTED", f"Submitted quotation for RFQ #{rfq_id} | ₹{live_total:,.2f}")
            st.session_state.pop("submit_rfq_id", None)
            st.success(f"Quotation submitted — Total ₹ {live_total:,.2f}")
            st.rerun()

    conn.close()