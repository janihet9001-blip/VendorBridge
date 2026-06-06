import streamlit as st
import pandas as pd
from datetime import datetime
from database import get_conn, log_activity
from utils.pdf_generator import generate_invoice_pdf
from utils.email_sender import send_invoice_email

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
    padding-top: 1.5rem !important; padding-bottom: 2rem !important;
    padding-left: 2rem !important;  padding-right: 2rem !important;
    max-width: 1400px !important;
}

::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #e8eaf6; }
::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.35); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(108,99,255,0.6); }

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
.page-header-title {
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.6rem;
    font-weight: 800; color: #fff; letter-spacing: -0.02em; position: relative; z-index: 1;
}
.page-header-sub {
    font-size: 0.82rem; color: rgba(255,255,255,0.75); margin-top: 0.3rem;
    font-weight: 500; position: relative; z-index: 1;
}

.vb-section {
    font-size: 0.72rem; font-weight: 700; color: #6c63ff;
    letter-spacing: 0.12em; text-transform: uppercase;
    display: flex; align-items: center; gap: 0.6rem; margin: 1.8rem 0 1rem;
}
.vb-section::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(108,99,255,0.3), transparent);
}

/* Invoice card */
.icard {
    background: #ffffff; border-radius: 16px; padding: 1.4rem 1.6rem;
    margin-bottom: 1rem; border: 1px solid rgba(108,99,255,0.08);
    border-left: 4px solid var(--card-accent, #6c63ff);
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.icard:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(108,99,255,0.12); }
.icard-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
.icard-title {
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1rem;
    font-weight: 700; color: #111827;
}
.icard-meta { font-size: 0.74rem; color: #9ca3af; margin-top: 0.2rem; }
.igrid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
.ifield-label { font-size: 0.65rem; font-weight: 700; color: #d1d5db; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.2rem; }
.ifield-value { font-size: 0.83rem; color: #374151; font-weight: 500; }
.ifield-value.big { font-size: 1rem; font-weight: 700; color: #111827; }

/* Badges */
.badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.68rem; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase; }
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-red    { background: #fee2e2; color: #991b1b; }
.badge-yellow { background: #fef3c7; color: #92400e; }
.badge-blue   { background: #dbeafe; color: #1e40af; }
.badge-gray   { background: #f3f4f6; color: #6b7280; }

/* Ready POs table */
.vb-table-wrap {
    background: #ffffff; border-radius: 16px; overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08); margin-bottom: 1.2rem;
}
.vb-table-wrap table { width: 100%; border-collapse: collapse; }
.vb-table-wrap thead tr { background: #fafbff; border-bottom: 2px solid #ede9fe; }
.vb-table-wrap thead th { padding: 0.85rem 1.2rem; text-align: left; color: #6c63ff; font-size: 0.68rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }
.vb-table-wrap tbody tr { border-bottom: 1px solid #f3f4f6; transition: background 0.15s; }
.vb-table-wrap tbody tr:last-child { border-bottom: none; }
.vb-table-wrap tbody tr:hover { background: #fafbff; }
.vb-table-wrap tbody td { padding: 0.85rem 1.2rem; font-size: 0.83rem; color: #374151; }
.mono { font-family: 'Courier New', monospace; font-size: 0.78rem; color: #6c63ff; font-weight: 600; background: rgba(108,99,255,0.07); padding: 2px 8px; border-radius: 6px; }

/* Action panels */
.action-panel {
    background: #ffffff; border-radius: 14px; padding: 1.3rem 1.4rem;
    border: 1px solid rgba(108,99,255,0.08);
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
}
.action-label { font-size: 0.68rem; font-weight: 700; color: #9ca3af; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.9rem; }

.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 2rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem; margin-bottom: 1rem;
}

/* Streamlit overrides */
input, textarea,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-testid="stTextInput"] input {
    background: #ffffff !important; background-color: #ffffff !important;
    color: #111827 !important; border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; font-family: 'Inter', sans-serif !important;
    font-size: 0.84rem !important; box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
input:focus { border-color: #6c63ff !important; box-shadow: 0 0 0 3px rgba(108,99,255,0.12) !important; outline: none !important; }
[data-baseweb="base-input"], [data-baseweb="input"] {
    background: #ffffff !important; background-color: #ffffff !important;
    border-radius: 10px !important; border: 1px solid #e5e7eb !important;
}
.stSelectbox > div > div { background: #ffffff !important; border: 1px solid #e5e7eb !important; border-radius: 10px !important; color: #111827 !important; }
[data-baseweb="select"] > div { background: #ffffff !important; border: 1px solid #e5e7eb !important; border-radius: 10px !important; color: #111827 !important; }
.stTextInput > label, .stSelectbox > label, [data-testid="stWidgetLabel"] label, [data-testid="stWidgetLabel"] p {
    color: #6b7280 !important; font-size: 0.78rem !important; font-weight: 600 !important;
}
button[kind="primary"], [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important; border-radius: 8px !important; color: #ffffff !important;
    font-weight: 600 !important; box-shadow: 0 4px 15px rgba(108,99,255,0.35) !important;
}
button[kind="primary"]:hover { transform: translateY(-1px) !important; }
.stButton > button {
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 8px !important; color: #374151 !important; font-weight: 500 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stButton > button:hover { border-color: #6c63ff !important; color: #6c63ff !important; }
div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }
hr { border-color: #f3f4f6 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""

ACCENT_MAP = {
    "unpaid":   "#ef4444",
    "sent":     "#f59e0b",
    "paid":     "#10b981",
    "rejected": "#9ca3af",
}

def _badge(status):
    m = {
        "unpaid":   ("badge-red",    "Unpaid"),
        "sent":     ("badge-yellow", "Sent"),
        "paid":     ("badge-green",  "Paid"),
        "rejected": ("badge-gray",   "Rejected"),
    }
    cls, lbl = m.get(status, ("badge-gray", status))
    return f'<span class="badge {cls}">{lbl}</span>'


def show(user):
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)
    st.markdown("""
    <div class="page-header">
        <div class="page-header-title">Invoices</div>
        <div class="page-header-sub">Generate, send, and track invoices</div>
    </div>
    """, unsafe_allow_html=True)

    conn    = get_conn()
    cursor  = conn.cursor()

    # ── SECTION 1: GENERATE INVOICE ─────────────────────────────────────────
    st.markdown('<div class="vb-section">Generate Invoice from PO</div>', unsafe_allow_html=True)

    cursor.execute("""
        SELECT po.id, po.po_number, v.name, po.total_amount, po.tax_amount, po.grand_total
        FROM purchase_orders po
        JOIN vendors v ON po.vendor_id = v.id
        WHERE po.status = 'issued'
        AND NOT EXISTS (SELECT 1 FROM invoices WHERE po_id = po.id)
    """)
    ready_pos = cursor.fetchall()

    if ready_pos:
        rows_html = "".join(f"""
        <tr>
            <td><span class="mono">{p[1]}</span></td>
            <td style="color:#374151;font-weight:500">{p[2]}</td>
            <td style="color:#111827;font-weight:600">&#8377;{p[3]:,.2f}</td>
            <td style="color:#111827;font-weight:700">&#8377;{p[5]:,.2f}</td>
        </tr>""" for p in ready_pos)

        st.markdown(f"""
        <div class="vb-table-wrap">
        <table>
            <thead><tr><th>PO Number</th><th>Vendor</th><th>Amount</th><th>Grand Total</th></tr></thead>
            <tbody>{rows_html}</tbody>
        </table></div>""", unsafe_allow_html=True)

        selected_idx = st.selectbox(
            "Select PO to invoice",
            range(len(ready_pos)),
            format_func=lambda i: f"{ready_pos[i][1]} — {ready_pos[i][2]}"
        )
        if st.button("Generate Invoice", type="primary"):
            po = ready_pos[selected_idx]
            cursor.execute("SELECT COUNT(*) FROM invoices WHERE DATE(created_at)=DATE('now')")
            inv_count      = cursor.fetchone()[0]
            invoice_number = f"INV-{datetime.now().strftime('%Y%m%d')}-{str(inv_count+1).zfill(3)}"
            cursor.execute(
                "INSERT INTO invoices (invoice_number,po_id,amount,tax,total,status,created_at) VALUES (?,?,?,?,?,'unpaid',datetime('now'))",
                (invoice_number, po[0], po[3], po[4], po[5])
            )
            cursor.execute("UPDATE purchase_orders SET status='invoiced' WHERE id=?", (po[0],))
            conn.commit()
            log_activity(user['id'], 'Generate Invoice', 'Invoices', f"Invoice {invoice_number} from PO {po[1]}")
            st.success(f"Invoice {invoice_number} generated.")
            st.rerun()
    else:
        st.markdown('<div class="empty-state">No POs ready for invoice generation.</div>', unsafe_allow_html=True)

    # ── SECTION 2: ALL INVOICES ──────────────────────────────────────────────
    st.markdown('<div class="vb-section">All Invoices</div>', unsafe_allow_html=True)

    cursor.execute("""
        SELECT i.id, i.invoice_number, v.name AS vendor_name, i.amount, i.tax, i.total, i.status, i.created_at
        FROM invoices i
        JOIN purchase_orders po ON i.po_id = po.id
        JOIN vendors         v  ON po.vendor_id = v.id
        ORDER BY i.created_at DESC
    """)
    all_invoices = cursor.fetchall()

    if not all_invoices:
        st.markdown('<div class="empty-state">No invoices found.</div>', unsafe_allow_html=True)
    else:
        for inv in all_invoices:
            accent = ACCENT_MAP.get(inv['status'], "#6c63ff")
            st.markdown(f"""
            <div class="icard" style="--card-accent:{accent}">
                <div class="icard-top">
                    <div>
                        <div class="icard-title">{inv['invoice_number']}</div>
                        <div class="icard-meta">{inv['vendor_name']} &nbsp;&middot;&nbsp; {str(inv['created_at'])[:10]}</div>
                    </div>
                    {_badge(inv['status'])}
                </div>
                <div class="igrid">
                    <div><div class="ifield-label">Amount</div><div class="ifield-value">&#8377;{inv['amount']:,.2f}</div></div>
                    <div><div class="ifield-label">Tax</div><div class="ifield-value">&#8377;{inv['tax']:,.2f}</div></div>
                    <div><div class="ifield-label">Total</div><div class="ifield-value big">&#8377;{inv['total']:,.2f}</div></div>
                    <div><div class="ifield-label">Status</div><div class="ifield-value">{inv['status'].capitalize()}</div></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ── ACTIONS ──────────────────────────────────────────────────────────
        st.markdown('<div class="vb-section">Invoice Actions</div>', unsafe_allow_html=True)

        inv_map  = {inv['id']: inv['invoice_number'] for inv in all_invoices}
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="action-panel"><div class="action-label">Download PDF</div>', unsafe_allow_html=True)
            dl_id = st.selectbox("Invoice", options=list(inv_map.keys()), format_func=lambda x: inv_map[x], key="dl_inv")
            if st.button("Download PDF"):
                inv = next(i for i in all_invoices if i['id'] == dl_id)
                cursor.execute("""
                    SELECT rf.title, rf.quantity FROM invoices i
                    JOIN purchase_orders po ON i.po_id = po.id
                    JOIN quotations q ON po.quotation_id = q.id
                    JOIN rfqs rf ON q.rfq_id = rf.id
                    WHERE i.id = ?
                """, (dl_id,))
                rfq = cursor.fetchone()
                inv_data = {
                    'invoice_number': inv['invoice_number'],
                    'vendor_name':    inv['vendor_name'],
                    'amount':         inv['amount'],
                    'tax_amount':     inv['tax'],
                    'grand_total':    inv['total'],
                    'rfq_title':      rfq[0] if rfq else 'N/A',
                    'quantity':       rfq[1] if rfq else 0,
                }
                pdf_bytes = generate_invoice_pdf(inv_data)
                st.download_button("Download", data=pdf_bytes, file_name=f"{inv['invoice_number']}.pdf", mime="application/pdf")
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="action-panel"><div class="action-label">Send by Email</div>', unsafe_allow_html=True)
            em_id    = st.selectbox("Invoice", options=list(inv_map.keys()), format_func=lambda x: inv_map[x], key="em_inv")
            em_email = st.text_input("Recipient email", placeholder="vendor@example.com")
            if st.button("Send Email"):
                if not em_email:
                    st.warning("Enter a recipient email.")
                else:
                    inv = next(i for i in all_invoices if i['id'] == em_id)
                    inv_data = {
                        'invoice_number': inv['invoice_number'],
                        'vendor_name':    inv['vendor_name'],
                        'amount':         inv['amount'],
                        'tax_amount':     inv['tax'],
                        'grand_total':    inv['total'],
                    }
                    pdf_bytes = generate_invoice_pdf(inv_data)
                    success   = send_invoice_email(em_email, pdf_bytes, inv['invoice_number'])
                    if success:
                        cursor.execute("UPDATE invoices SET status='sent' WHERE id=?", (em_id,))
                        conn.commit()
                        log_activity(user['id'], 'Send Invoice', 'Invoices', f"{inv['invoice_number']} to {em_email}")
                        st.success(f"Sent to {em_email}.")
                    else:
                        st.error("Failed to send email.")
            st.markdown('</div>', unsafe_allow_html=True)

    conn.close()