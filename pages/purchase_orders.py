import streamlit as st
from datetime import datetime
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

[data-testid="stAppViewContainer"] {
    background: #f0f2f8 !important;
    min-height: 100vh;
}
[data-testid="stMain"] { background: #f0f2f8 !important; }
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
    position: relative; overflow: hidden;
    box-shadow: 0 8px 32px rgba(108,99,255,0.3);
}
.page-header::before {
    content: ''; position: absolute;
    top: -60px; right: -60px;
    width: 240px; height: 240px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.page-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.6rem; font-weight: 800;
    color: #ffffff; letter-spacing: -0.02em;
    position: relative; z-index: 1;
}
.page-sub {
    font-size: 0.82rem; color: rgba(255,255,255,0.75);
    margin-top: 0.3rem; font-weight: 500;
    position: relative; z-index: 1;
}

/* ── Section header ── */
.vb-section {
    font-size: 0.72rem; font-weight: 700;
    color: #6c63ff; letter-spacing: 0.12em;
    text-transform: uppercase;
    display: flex; align-items: center; gap: 0.6rem;
    margin: 1.8rem 0 1rem;
}
.vb-section::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(108,99,255,0.3), transparent);
}

/* ── Table ── */
.vb-table-wrap {
    background: #ffffff;
    border-radius: 16px; overflow: hidden;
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
    padding: 0.85rem 1.2rem; text-align: left;
    color: #6c63ff; font-size: 0.68rem; font-weight: 700;
    letter-spacing: 0.1em; text-transform: uppercase;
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

/* ── Badges ── */
.badge {
    display: inline-block; padding: 4px 12px;
    border-radius: 20px; font-size: 0.68rem;
    font-weight: 700; letter-spacing: 0.04em;
    text-transform: uppercase; white-space: nowrap;
}
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-yellow { background: #fef3c7; color: #92400e; }
.badge-red    { background: #fee2e2; color: #991b1b; }
.badge-blue   { background: #dbeafe; color: #1e40af; }
.badge-gray   { background: #f3f4f6; color: #6b7280; }
.badge-purple { background: #ede9fe; color: #6c63ff; }
.badge-orange { background: #ffedd5; color: #c2410c; }

/* ── PO card (all POs section) ── */
.vb-po-card {
    background: #ffffff;
    border-radius: 16px; padding: 1.4rem 1.5rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
    border-left: 4px solid #6c63ff;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.vb-po-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(108,99,255,0.12);
}
.po-card-top {
    display: flex; align-items: center;
    justify-content: space-between; margin-bottom: 1rem;
}
.po-number-tag {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1rem; font-weight: 800; color: #6c63ff;
}
.po-card-meta { font-size: 0.76rem; color: #9ca3af; margin-top: 0.15rem; }
.po-grid {
    display: grid; grid-template-columns: repeat(4,1fr);
    gap: 0.9rem;
}
.field-label {
    font-size: 0.65rem; font-weight: 700;
    color: #d1d5db; text-transform: uppercase;
    letter-spacing: 0.08em; margin-bottom: 0.2rem;
}
.field-value { font-size: 0.82rem; color: #374151; font-weight: 500; }
.field-value.big {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.1rem; font-weight: 800; color: #111827;
}

/* ── Ready-to-PO table ── */
.ready-table {
    background: #ffffff; border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
    margin-bottom: 1.2rem;
}
.ready-header {
    display: grid; grid-template-columns: 2fr 1fr 1fr 1fr 1fr;
    gap: 10px; padding: 0.75rem 1.2rem;
    background: #fafbff; border-bottom: 2px solid #ede9fe;
    font-size: 0.67rem; font-weight: 700; color: #6c63ff;
    text-transform: uppercase; letter-spacing: 0.09em;
}
.ready-row {
    display: grid; grid-template-columns: 2fr 1fr 1fr 1fr 1fr;
    gap: 10px; padding: 0.8rem 1.2rem;
    border-bottom: 1px solid #f3f4f6;
    align-items: center; font-size: 0.83rem; color: #374151;
    transition: background 0.15s;
}
.ready-row:last-child { border-bottom: none; }
.ready-row:hover { background: #fafbff; }

/* ── Info banner ── */
.info-banner {
    background: #ede9fe; border-left: 3px solid #6c63ff;
    border-radius: 0 10px 10px 0; padding: 0.8rem 1.1rem;
    color: #4c1d95; font-size: 0.83rem; margin-bottom: 1rem;
}

/* ── Empty state ── */
.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 3rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem;
}

/* ── Streamlit overrides ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; color: #111827 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.84rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stTextInput > label, .stTextArea > label,
.stSelectbox > label, .stNumberInput > label {
    color: #6b7280 !important;
    font-size: 0.78rem !important; font-weight: 600 !important;
}
.stSelectbox > div > div {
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

div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }
hr { border-color: #f3f4f6 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""


def _badge(status):
    m = {
        "pending":      "gray",
        "issued":       "blue",
        "confirmed":    "green",
        "acknowledged": "blue",
        "in_transit":   "yellow",
        "invoiced":     "yellow",
        "completed":    "green",
        "cancelled":    "red",
    }
    kind = m.get(status.lower(), "gray")
    return f'<span class="badge badge-{kind}">{status.upper()}</span>'


def section_header(icon, title):
    st.markdown(
        f'<div class="vb-section">{icon}&nbsp;{title}</div>',
        unsafe_allow_html=True,
    )


def show(user):
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <div class="page-title">📦 Purchase Orders</div>
        <div class="page-sub">Generate and manage purchase orders from approved quotations</div>
    </div>
    """, unsafe_allow_html=True)

    conn = get_conn()
    cursor = conn.cursor()

    # ── SECTION 1: GENERATE PO ──────────────────────────────────────────────
    section_header("✨", "Generate PO from Approved Quotations")

    cursor.execute("""
        SELECT q.id, rf.title, v.name, q.unit_price, rf.quantity, q.total_price
        FROM quotations q
        JOIN rfqs rf ON q.rfq_id = rf.id
        JOIN vendors v ON q.vendor_id = v.id
        WHERE q.status = 'approved'
        AND NOT EXISTS (SELECT 1 FROM purchase_orders WHERE quotation_id = q.id)
    """)
    ready = cursor.fetchall()

    if ready:
        st.markdown("""
        <div class="ready-table">
            <div class="ready-header">
                <span>RFQ Title</span><span>Vendor</span>
                <span>Unit Price</span><span>Qty</span><span>Total</span>
            </div>
        """ + "".join([
            f'<div class="ready-row">'
            f'<span style="font-weight:600;color:#111827">{r[1]}</span>'
            f'<span>{r[2]}</span>'
            f'<span style="font-weight:600">₹{r[3]:,.2f}</span>'
            f'<span>{r[4]}</span>'
            f'<span style="font-weight:700;color:#6c63ff">₹{r[5]:,.2f}</span>'
            f'</div>'
            for r in ready
        ]) + "</div>", unsafe_allow_html=True)

        selected_idx = st.selectbox(
            "Select quotation to generate PO",
            range(len(ready)),
            format_func=lambda i: f"{ready[i][1]} — {ready[i][2]}"
        )

        if st.button("⚡ Generate Purchase Order", type="primary"):
            q = ready[selected_idx]
            quotation_id = q[0]
            total_price  = q[5]
            tax_amount   = total_price * 0.18
            grand_total  = total_price + tax_amount

            cursor.execute("SELECT COUNT(*) FROM purchase_orders WHERE DATE(created_at)=DATE('now')")
            po_count  = cursor.fetchone()[0]
            po_number = f"PO-{datetime.now().strftime('%Y%m%d')}-{str(po_count+1).zfill(3)}"

            cursor.execute("SELECT vendor_id FROM quotations WHERE id=?", (quotation_id,))
            vendor_id = cursor.fetchone()[0]

            cursor.execute(
                "INSERT INTO purchase_orders (po_number,quotation_id,vendor_id,total_amount,tax_amount,grand_total,status,created_at) VALUES (?,?,?,?,?,?,'issued',datetime('now'))",
                (po_number, quotation_id, vendor_id, total_price, tax_amount, grand_total)
            )
            cursor.execute("UPDATE quotations SET status='po_generated' WHERE id=?", (quotation_id,))
            conn.commit()
            log_activity(user['id'], 'Generate PO', 'Purchase Orders', f"PO {po_number} from quotation {quotation_id}")
            st.success(f"✅ PO {po_number} generated successfully.")
            st.rerun()
    else:
        st.markdown(
            '<div class="info-banner">ℹ️ No approved quotations are ready for PO generation at the moment.</div>',
            unsafe_allow_html=True
        )

    # ── SECTION 2: ALL POs ───────────────────────────────────────────────────
    section_header("📋", "All Purchase Orders")

    cursor.execute("""
        SELECT po.id, po.po_number, v.name AS vendor_name, v.company_name,
               po.total_amount, po.tax_amount, po.grand_total, po.status, po.created_at
        FROM purchase_orders po
        JOIN vendors v ON po.vendor_id = v.id
        ORDER BY po.created_at DESC
    """)
    all_pos = cursor.fetchall()

    if not all_pos:
        st.markdown('<div class="empty-state">📭 No purchase orders yet.</div>', unsafe_allow_html=True)
    else:
        for po in all_pos:
            left_color = {
                "issued": "#3b82f6", "acknowledged": "#3b82f6",
                "in_transit": "#f59e0b", "invoiced": "#f59e0b",
                "completed": "#10b981", "cancelled": "#ef4444",
            }.get(po['status'], "#6c63ff")
            st.markdown(f"""
            <div class="vb-po-card" style="border-left-color:{left_color}">
                <div class="po-card-top">
                    <div>
                        <div class="po-number-tag">{po['po_number']}</div>
                        <div class="po-card-meta">{po['company_name']} &nbsp;·&nbsp; {str(po['created_at'])[:10]}</div>
                    </div>
                    {_badge(po['status'])}
                </div>
                <div class="po-grid">
                    <div><div class="field-label">Vendor</div><div class="field-value">{po['vendor_name']}</div></div>
                    <div><div class="field-label">Amount</div><div class="field-value">₹{po['total_amount']:,.2f}</div></div>
                    <div><div class="field-label">Tax (18%)</div><div class="field-value">₹{po['tax_amount']:,.2f}</div></div>
                    <div><div class="field-label">Grand Total</div><div class="field-value big">₹{po['grand_total']:,.2f}</div></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── SECTION 3: UPDATE STATUS ─────────────────────────────────────────────
    section_header("🔄", "Update PO Status")

    cursor.execute("""
        SELECT po.id, po.po_number, po.status, v.name AS vendor_name
        FROM purchase_orders po
        JOIN vendors v ON po.vendor_id = v.id
        WHERE po.status NOT IN ('completed','cancelled')
        ORDER BY po.created_at DESC
    """)
    active_pos = cursor.fetchall()

    STATUS_FLOW = {
        "issued":       ["acknowledged", "cancelled"],
        "acknowledged": ["in_transit",   "cancelled"],
        "in_transit":   ["completed",    "cancelled"],
        "invoiced":     ["acknowledged", "in_transit", "completed", "cancelled"],
    }
    STATUS_LABELS = {
        "acknowledged": "✔ Mark Acknowledged",
        "in_transit":   "🚚 Mark In Transit",
        "completed":    "✅ Mark Completed",
        "cancelled":    "✕ Cancel PO",
    }

    if not active_pos:
        st.markdown(
            '<div class="info-banner">ℹ️ No active purchase orders to update.</div>',
            unsafe_allow_html=True
        )
    else:
        for po in active_pos:
            next_statuses = STATUS_FLOW.get(po['status'], [])
            if not next_statuses:
                continue
            with st.expander(f"{po['po_number']}  ·  {po['vendor_name']}  ·  {po['status'].upper()}"):
                note = st.text_input("Note (optional)", key=f"note_{po['id']}", placeholder="e.g. Dispatched via BlueDart")
                cols = st.columns(len(next_statuses))
                for i, new_status in enumerate(next_statuses):
                    with cols[i]:
                        btn_type = "primary" if new_status != "cancelled" else "secondary"
                        if st.button(STATUS_LABELS.get(new_status, new_status), key=f"st_{po['id']}_{new_status}", type=btn_type):
                            cursor.execute("UPDATE purchase_orders SET status=? WHERE id=?", (new_status, po['id']))
                            cursor.execute(
                                "INSERT INTO po_tracking (po_id,status,updated_by,note,created_at) VALUES (?,?,?,?,datetime('now'))",
                                (po['id'], new_status, user['id'], note.strip() or None)
                            )
                            conn.commit()
                            log_activity(user['id'], f"Updated PO to {new_status}", "Purchase Orders", f"{po['po_number']} -> {new_status}")
                            st.success(f"✅ {po['po_number']} updated to {new_status}.")
                            st.rerun()

    conn.close()