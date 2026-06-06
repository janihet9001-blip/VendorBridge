import streamlit as st
from database import get_conn, log_activity

try:
    from utils.pdf_generator import generate_invoice_pdf as generate_po_pdf
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

GST_RATE = 0.18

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
    box-shadow: 0 8px 32px rgba(108,99,255,0.3);
    position: relative; overflow: hidden;
}
.page-hero::before {
    content:''; position:absolute; top:-60px; right:-60px;
    width:220px; height:220px; border-radius:50%;
    background:radial-gradient(circle,rgba(255,255,255,0.15) 0%,transparent 70%);
    pointer-events:none;
}
.page-hero::after {
    content:''; position:absolute; bottom:-50px; left:25%;
    width:180px; height:180px; border-radius:50%;
    background:radial-gradient(circle,rgba(255,255,255,0.1) 0%,transparent 70%);
    pointer-events:none;
}
.page-hero-title {
    font-family:'Plus Jakarta Sans',sans-serif; font-size:1.5rem;
    font-weight:800; color:#fff; letter-spacing:-0.02em;
    position:relative; z-index:1;
}
.page-hero-sub {
    font-size:0.82rem; color:rgba(255,255,255,0.75);
    margin-top:0.3rem; position:relative; z-index:1;
}

.vb-section {
    font-size:0.72rem; font-weight:700; color:#6c63ff;
    letter-spacing:0.12em; text-transform:uppercase;
    display:flex; align-items:center; gap:0.6rem;
    margin:1.8rem 0 1rem;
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
.vb-table-wrap thead tr { background:#fafbff; border-bottom:2px solid #ede9fe; }
.vb-table-wrap thead th {
    padding:0.85rem 1.2rem; text-align:left; color:#6c63ff;
    font-size:0.68rem; font-weight:700;
    letter-spacing:0.1em; text-transform:uppercase;
}
.vb-table-wrap tbody tr {
    border-bottom:1px solid #f3f4f6; transition:background 0.15s;
}
.vb-table-wrap tbody tr:last-child { border-bottom:none; }
.vb-table-wrap tbody tr:hover { background:#fafbff; }
.vb-table-wrap tbody td { padding:0.85rem 1.2rem; font-size:0.83rem; color:#374151; }
.vb-table-wrap .mono {
    font-family:'Courier New',monospace; font-size:0.78rem;
    color:#6c63ff; font-weight:600;
    background:rgba(108,99,255,0.07); padding:2px 8px; border-radius:6px;
}

.badge {
    display:inline-block; padding:4px 12px; border-radius:20px;
    font-size:0.68rem; font-weight:700; letter-spacing:0.04em;
    text-transform:uppercase; white-space:nowrap;
}
.badge-blue   { background:#dbeafe; color:#1e40af; }
.badge-green  { background:#d1fae5; color:#065f46; }
.badge-red    { background:#fee2e2; color:#991b1b; }
.badge-amber  { background:#fef3c7; color:#92400e; }
.badge-gray   { background:#f3f4f6; color:#6b7280; }
.badge-purple { background:#ede9fe; color:#6c63ff; }

.detail-card {
    background:#ffffff; border:1px solid rgba(108,99,255,0.1);
    border-radius:18px; padding:1.8rem 2rem;
    box-shadow:0 4px 16px rgba(108,99,255,0.08);
    margin-top:0.5rem;
}
.detail-card-header {
    display:flex; align-items:flex-start;
    justify-content:space-between;
    padding-bottom:1.2rem;
    border-bottom:1px solid #f3f4f6;
    margin-bottom:1.4rem;
}
.detail-po-number {
    font-family:'Plus Jakarta Sans',sans-serif;
    font-size:1.2rem; font-weight:800; color:#6c63ff;
}
.detail-po-date {
    font-size:0.76rem; color:#9ca3af; margin-top:0.2rem;
}

.detail-grid {
    display:grid; grid-template-columns:1fr 1fr;
    gap:1rem; margin-bottom:1.4rem;
}
.field-label {
    font-size:0.65rem; font-weight:700; color:#9ca3af;
    text-transform:uppercase; letter-spacing:0.08em; margin-bottom:4px;
}
.field-value {
    font-size:0.88rem; color:#111827; font-weight:500;
}

.section-mini-label {
    font-size:0.65rem; font-weight:700; color:#6c63ff;
    text-transform:uppercase; letter-spacing:0.1em;
    margin-bottom:0.7rem; margin-top:0.2rem;
}

.vendor-grid {
    display:grid; grid-template-columns:1fr 1fr; gap:1rem;
    background:#fafbff; border:1px solid #ede9fe;
    border-radius:12px; padding:1.1rem 1.2rem;
    margin-bottom:1.4rem;
}

.price-table {
    background:#fafbff; border:1px solid #ede9fe;
    border-radius:12px; overflow:hidden; margin-bottom:0.5rem;
}
.price-row {
    display:grid; grid-template-columns:3fr 1fr 1fr 1fr;
    gap:12px; padding:0.75rem 1.1rem;
    border-bottom:1px solid #f3f4f6;
    font-size:0.83rem; color:#374151;
}
.price-row:last-child { border-bottom:none; }
.price-header {
    background:#f5f3ff;
    font-size:0.65rem; font-weight:700; color:#6c63ff;
    text-transform:uppercase; letter-spacing:0.08em;
}
.price-total {
    font-weight:700; color:#111827; font-size:0.95rem;
}
.price-grand {
    background:linear-gradient(135deg,rgba(108,99,255,0.05),rgba(139,92,246,0.05));
    border-top:2px solid #ede9fe !important;
}

.empty-state {
    background:#fafbff; color:#9ca3af; text-align:center;
    padding:3rem 1rem; border:1px dashed #c7d2fe;
    border-radius:16px; font-size:0.85rem;
}

.stButton > button {
    background:#ffffff !important;
    border:1px solid #e5e7eb !important;
    border-radius:8px !important; color:#374151 !important;
    font-weight:500 !important;
    box-shadow:0 1px 3px rgba(0,0,0,0.05) !important;
    transition:all 0.2s ease !important;
}
.stButton > button:hover {
    border-color:#6c63ff !important;
    color:#6c63ff !important;
    box-shadow:0 0 0 3px rgba(108,99,255,0.1) !important;
}
button[kind="primary"] {
    background:linear-gradient(135deg,#6c63ff,#8b5cf6) !important;
    border:none !important; color:#fff !important;
    font-weight:600 !important;
    box-shadow:0 4px 15px rgba(108,99,255,0.35) !important;
}
button[kind="primary"]:hover {
    transform:translateY(-1px) !important;
    box-shadow:0 6px 20px rgba(108,99,255,0.45) !important;
}

div[data-testid="stAlert"] { border-radius:10px !important; font-size:0.83rem !important; }
hr { border-color:#f3f4f6 !important; }
</style>
"""

PO_STATUS_BADGE = {
    "issued":       "badge-blue",
    "invoiced":     "badge-amber",
    "acknowledged": "badge-green",
    "in_transit":   "badge-amber",
    "completed":    "badge-green",
    "cancelled":    "badge-red",
}
PO_STATUS_LABEL = {
    "issued":       "Issued",
    "invoiced":     "Invoiced",
    "acknowledged": "Acknowledged",
    "in_transit":   "In Transit",
    "completed":    "Completed",
    "cancelled":    "Cancelled",
}

def _badge(status):
    cls = PO_STATUS_BADGE.get(status, "badge-gray")
    lbl = PO_STATUS_LABEL.get(status, status.capitalize())
    return f'<span class="badge {cls}">{lbl}</span>'


def show(user):
    st.markdown(CSS, unsafe_allow_html=True)

    st.markdown("""
        <div class="page-hero">
            <div class="page-hero-title">📦 My Purchase Orders</div>
            <div class="page-hero-sub">Purchase Orders raised for your approved quotations</div>
        </div>
    """, unsafe_allow_html=True)

    conn = get_conn()

    vendor_row = conn.execute(
        "SELECT v.id, v.company_name, v.email, v.phone, v.address FROM vendors v WHERE v.user_id = ?",
        (user["id"],),
    ).fetchone()

    if not vendor_row:
        st.error("No vendor profile found for your account.")
        conn.close()
        return

    vendor_id = vendor_row["id"]

    purchase_orders = conn.execute(
        """
        SELECT po.id, po.po_number, po.total_amount, po.tax_amount, po.grand_total,
               po.status, po.created_at AS po_date,
               r.title AS rfq_title, r.description AS rfq_description, r.quantity,
               q.unit_price, q.delivery_days, q.notes AS quotation_notes
        FROM purchase_orders po
        JOIN quotations q ON q.id = po.quotation_id
        JOIN rfqs r ON r.id = q.rfq_id
        WHERE po.vendor_id = ?
        ORDER BY po.created_at DESC
        """,
        (vendor_id,),
    ).fetchall()

    if not purchase_orders:
        st.markdown(
            '<div class="empty-state">No Purchase Orders have been issued to you yet.</div>',
            unsafe_allow_html=True,
        )
        conn.close()
        return

    if "view_po_id" not in st.session_state:
        st.session_state.view_po_id = None

    # ── PO Table ──────────────────────────────────────────────────────────────
    st.markdown('<div class="vb-section">📋 &nbsp;Purchase Order List</div>', unsafe_allow_html=True)

    rows_html = "".join(f"""
    <tr>
        <td><span class="mono">{po['po_number']}</span></td>
        <td style="font-weight:600;color:#111827">{po['rfq_title']}</td>
        <td>₹{po['total_amount']:,.2f}</td>
        <td style="color:#9ca3af">₹{po['tax_amount']:,.2f}</td>
        <td style="font-weight:700;color:#111827">₹{po['grand_total']:,.2f}</td>
        <td style="color:#9ca3af;font-size:0.76rem">{str(po['po_date'])[:10] if po['po_date'] else '—'}</td>
        <td>{_badge(po['status'])}</td>
        <td>—</td>
    </tr>
    """ for po in purchase_orders)

    st.markdown(f"""
    <div class="vb-table-wrap">
    <table>
        <thead><tr>
            <th>PO Number</th><th>RFQ Title</th><th>Amount</th>
            <th>Tax</th><th>Grand Total</th><th>Date</th><th>Status</th><th>Action</th>
        </tr></thead>
        <tbody>{rows_html}</tbody>
    </table></div>
    """, unsafe_allow_html=True)

    for po in purchase_orders:
        if st.button(f"View — {po['po_number']}", key=f"view_po_{po['id']}"):
            st.session_state.view_po_id = po["id"]

    # ── Detail panel ──────────────────────────────────────────────────────────
    if st.session_state.view_po_id:
        po = next((p for p in purchase_orders if p["id"] == st.session_state.view_po_id), None)
        if not po:
            st.session_state.view_po_id = None
            st.rerun()

        st.markdown('<div class="vb-section">🔍 &nbsp;Purchase Order Detail</div>', unsafe_allow_html=True)

        quantity   = po["quantity"]
        unit_price = po["unit_price"]
        subtotal   = quantity * unit_price
        gst_amount = subtotal * GST_RATE
        grand      = subtotal + gst_amount
        date_str   = str(po["po_date"])[:10] if po["po_date"] else "—"

        st.markdown(f"""
        <div class="detail-card">

            <div class="detail-card-header">
                <div>
                    <div class="detail-po-number">{po['po_number']}</div>
                    <div class="detail-po-date">Issued on {date_str}</div>
                </div>
                {_badge(po['status'])}
            </div>

            <div class="detail-grid">
                <div>
                    <div class="field-label">RFQ Title</div>
                    <div class="field-value">{po['rfq_title']}</div>
                </div>
                <div>
                    <div class="field-label">Delivery Days</div>
                    <div class="field-value">{po['delivery_days']} days</div>
                </div>
                <div>
                    <div class="field-label">Notes / Terms</div>
                    <div class="field-value">{po['quotation_notes'] or '—'}</div>
                </div>
                <div>
                    <div class="field-label">Status</div>
                    <div class="field-value">{PO_STATUS_LABEL.get(po['status'], po['status'])}</div>
                </div>
            </div>

            <div class="section-mini-label">Vendor Details</div>
            <div class="vendor-grid">
                <div>
                    <div class="field-label">Company</div>
                    <div class="field-value">{vendor_row['company_name']}</div>
                </div>
                <div>
                    <div class="field-label">Email</div>
                    <div class="field-value">{vendor_row['email'] or '—'}</div>
                </div>
                <div>
                    <div class="field-label">Phone</div>
                    <div class="field-value">{vendor_row['phone'] or '—'}</div>
                </div>
                <div>
                    <div class="field-label">Address</div>
                    <div class="field-value">{vendor_row['address'] or '—'}</div>
                </div>
            </div>

            <div class="section-mini-label">Pricing Breakdown</div>
            <div class="price-table">
                <div class="price-row price-header">
                    <span>Item</span><span>Qty</span><span>Unit Price</span><span>Subtotal</span>
                </div>
                <div class="price-row">
                    <span style="font-weight:500;color:#111827">{po['rfq_title']}</span>
                    <span>{quantity}</span>
                    <span>₹{unit_price:,.2f}</span>
                    <span>₹{subtotal:,.2f}</span>
                </div>
                <div class="price-row" style="color:#6b7280">
                    <span style="grid-column:1/4;text-align:right">GST (18%)</span>
                    <span>₹{gst_amount:,.2f}</span>
                </div>
                <div class="price-row price-grand">
                    <span class="price-total" style="grid-column:1/4">Grand Total</span>
                    <span class="price-total" style="color:#6c63ff">₹{grand:,.2f}</span>
                </div>
            </div>

        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

        if PDF_AVAILABLE:
            po_data = {
                "po_number": po["po_number"], "po_date": date_str,
                "rfq_title": po["rfq_title"], "rfq_description": po["rfq_description"],
                "quantity": quantity, "unit_price": unit_price,
                "subtotal": subtotal, "gst_rate": GST_RATE * 100,
                "gst_amount": gst_amount, "grand_total": grand,
                "delivery_days": po["delivery_days"], "notes": po["quotation_notes"],
                "vendor": {
                    "company_name": vendor_row["company_name"],
                    "email": vendor_row["email"],
                    "phone": vendor_row["phone"],
                    "address": vendor_row["address"],
                },
            }
            try:
                pdf_bytes = generate_po_pdf(po_data)
                st.download_button(
                    "Download PO as PDF", data=pdf_bytes,
                    file_name=f"PO_{po['po_number']}.pdf",
                    mime="application/pdf", type="primary",
                )
                log_activity(
                    user["id"], "Download PO", "My Purchase Orders",
                    f"Downloaded PO {po['po_number']}"
                )
            except Exception as e:
                st.error(f"PDF generation failed: {e}")

        if st.button("Close", key="close_po_detail"):
            st.session_state.view_po_id = None
            st.rerun()

    conn.close()