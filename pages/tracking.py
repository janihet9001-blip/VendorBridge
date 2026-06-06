# pages/tracking.py
import streamlit as st
from database import get_conn
from collections import defaultdict

PO_STEPS = ["issued", "acknowledged", "in_transit", "completed"]

PO_STEP_LABELS = {
    "issued":       "PO Issued",
    "acknowledged": "Acknowledged",
    "in_transit":   "In Transit",
    "completed":    "Delivered",
    "cancelled":    "Cancelled",
}

INV_COLORS = {
    "unpaid":   ("yellow", "Payment Pending"),
    "sent":     ("blue",   "Invoice Sent"),
    "paid":     ("green",  "Payment Received"),
    "rejected": ("red",    "Payment Rejected"),
}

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
.page-header::after {
    content: ''; position: absolute;
    bottom: -50px; left: 25%;
    width: 180px; height: 180px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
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

.track-card {
    background: #ffffff;
    border-radius: 18px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07), 0 1px 3px rgba(0,0,0,0.04);
    border: 1px solid rgba(108,99,255,0.08);
    border-left: 4px solid var(--left, #6c63ff);
}
.track-card-header {
    display: flex; align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 1.4rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid #f3f4f6;
}
.track-po-number {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.05rem; font-weight: 800; color: #6c63ff;
}
.track-po-rfq {
    font-size: 0.83rem; font-weight: 600; color: #111827;
    margin-top: 0.2rem;
}
.track-po-vendor {
    font-size: 0.74rem; color: #9ca3af; margin-top: 0.15rem;
}
.track-meta {
    display: flex; gap: 2rem; align-items: center;
}
.track-meta-item { text-align: right; }
.track-meta-label {
    font-size: 0.65rem; font-weight: 700; color: #d1d5db;
    text-transform: uppercase; letter-spacing: 0.08em;
}
.track-meta-value {
    font-size: 0.9rem; font-weight: 700; color: #111827;
    margin-top: 0.15rem;
}

.step-track-wrap {
    display: flex; align-items: flex-start;
    margin: 1.2rem 0 1rem; position: relative;
}
.step-item {
    flex: 1; display: flex; flex-direction: column;
    align-items: center; position: relative; z-index: 1;
}
.step-item:not(:last-child)::after {
    content: '';
    position: absolute;
    top: 14px; left: 50%; right: -50%;
    height: 2px;
    background: var(--line-color, #e5e7eb);
    z-index: 0;
}
.step-circle {
    width: 28px; height: 28px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.7rem; font-weight: 800;
    position: relative; z-index: 1;
    border: 2px solid var(--c-border, #e5e7eb);
    background: var(--c-bg, #ffffff);
    color: var(--c-text, #9ca3af);
}
.step-label {
    font-size: 0.68rem; font-weight: 600;
    margin-top: 0.45rem; text-align: center;
    letter-spacing: 0.02em; line-height: 1.3;
}
.step-time {
    font-size: 0.62rem; color: #a78bfa;
    margin-top: 0.2rem; text-align: center;
}

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #6c63ff, #8b5cf6) !important;
    border-radius: 99px !important;
}
[data-testid="stProgressBar"] > div {
    background: #ede9fe !important;
    border-radius: 99px !important;
    height: 6px !important;
}

.inv-strip {
    display: flex; align-items: center; gap: 1rem;
    border-radius: 10px; padding: 0.7rem 1.1rem;
    margin-top: 0.4rem;
}
.inv-strip-label { font-size: 0.78rem; font-weight: 700; }
.inv-strip-detail { font-size: 0.76rem; opacity: 0.85; }
.inv-none {
    font-size: 0.8rem; color: #9ca3af;
    font-style: italic; margin-top: 0.3rem;
}

.timeline-row {
    display: flex; align-items: flex-start; gap: 1rem;
    padding: 0.7rem 0; border-bottom: 1px solid #f3f4f6;
}
.timeline-row:last-child { border-bottom: none; }
.tl-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #6c63ff; margin-top: 0.35rem; flex-shrink: 0;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.12);
}
.tl-label { font-size: 0.83rem; color: #111827; font-weight: 600; }
.tl-note  { font-size: 0.74rem; color: #6b7280; margin-top: 2px; font-style: italic; }
.tl-by    { font-size: 0.70rem; color: #9ca3af; margin-top: 2px; }
.tl-time  { font-size: 0.70rem; color: #d1d5db; margin-left: auto; white-space: nowrap; }

.alert-red {
    background: #fee2e2; border-left: 3px solid #ef4444;
    border-radius: 0 10px 10px 0; padding: 0.7rem 1rem;
    color: #991b1b; font-size: 0.82rem; font-weight: 500;
    margin-bottom: 0.6rem;
}
.alert-yellow {
    background: #fef3c7; border-left: 3px solid #f59e0b;
    border-radius: 0 10px 10px 0; padding: 0.7rem 1rem;
    color: #92400e; font-size: 0.82rem; font-weight: 500;
    margin-bottom: 0.6rem;
}
.alert-green {
    background: #d1fae5; border-left: 3px solid #10b981;
    border-radius: 0 10px 10px 0; padding: 0.7rem 1rem;
    color: #065f46; font-size: 0.82rem; font-weight: 500;
    margin-bottom: 0.6rem;
}
.alert-blue {
    background: #dbeafe; border-left: 3px solid #3b82f6;
    border-radius: 0 10px 10px 0; padding: 0.7rem 1rem;
    color: #1e40af; font-size: 0.82rem; font-weight: 500;
    margin-bottom: 0.6rem;
}

.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 3rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem;
}

.stSelectbox > div > div {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; color: #111827 !important;
}
.stSelectbox > label {
    color: #6b7280 !important;
    font-size: 0.78rem !important; font-weight: 600 !important;
}
.stExpander {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 12px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
    margin-top: 0.6rem !important;
}
.stExpander summary { color: #374151 !important; font-size: 0.83rem !important; }

button[kind="primary"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important; border-radius: 8px !important;
    color: #ffffff !important; font-weight: 600 !important;
}
.stButton > button {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important; color: #374151 !important;
    font-weight: 500 !important;
}
.stButton > button:hover {
    border-color: #6c63ff !important; color: #6c63ff !important;
}

div[data-testid="stAlert"] { border-radius: 10px !important; }
hr { border-color: #f3f4f6 !important; }
</style>
"""


def section_header(title):
    st.markdown(f'<div class="vb-section">{title}</div>', unsafe_allow_html=True)


def _badge(text, kind="gray"):
    return f'<span class="badge badge-{kind}">{text}</span>'


def _step_style(state):
    if state == "active":
        return (
            "--c-border:#6c63ff;--c-bg:linear-gradient(135deg,#6c63ff,#8b5cf6);"
            "--c-text:#ffffff;--line-color:#ede9fe;"
        )
    elif state == "done":
        return (
            "--c-border:#10b981;--c-bg:#10b981;"
            "--c-text:#ffffff;--line-color:#6c63ff;"
        )
    else:
        return (
            "--c-border:#e5e7eb;--c-bg:#ffffff;"
            "--c-text:#d1d5db;--line-color:#e5e7eb;"
        )


def status_index(status):
    try:
        return PO_STEPS.index(status)
    except ValueError:
        return -1


def render_pos(pos, invoice_map, tracking_map):
    for po in pos:
        po_id        = po["id"]
        po_status    = po["po_status"]
        inv          = invoice_map.get(po_id)
        history      = tracking_map.get(po_id, [])
        history_time = {h["status"]: h["created_at"] for h in history}

        status_badge_map = {
            "issued":       "blue",
            "acknowledged": "blue",
            "in_transit":   "yellow",
            "completed":    "green",
            "cancelled":    "red",
        }
        left_color_map = {
            "issued":       "#3b82f6",
            "acknowledged": "#3b82f6",
            "in_transit":   "#f59e0b",
            "completed":    "#10b981",
            "cancelled":    "#ef4444",
        }
        left_color  = left_color_map.get(po_status, "#6c63ff")
        badge_kind  = status_badge_map.get(po_status, "gray")
        vendor_line = (
            f'<div class="track-po-vendor">Vendor: {po["vendor_name"]}</div>'
            if "vendor_name" in po.keys() else ""
        )

        # ── Build steps block as string ───────────────────────────────────
        if po_status == "cancelled":
            steps_block  = '<div class="alert-red" style="margin-top:0.8rem">This Purchase Order has been Cancelled.</div>'
            progress_val = None
        else:
            current_idx = status_index(po_status)
            steps_html  = '<div class="step-track-wrap">'
            for i, step in enumerate(PO_STEPS):
                if i < current_idx:
                    state, symbol = "done", "&#10003;"
                elif i == current_idx:
                    state, symbol = "active", str(i + 1)
                else:
                    state, symbol = "pending", str(i + 1)

                timestamp   = history_time.get(step, "")
                time_str    = str(timestamp)[:16] if timestamp else "Pending"
                style       = _step_style(state)
                label_color = (
                    "#6c63ff" if state == "active"
                    else "#374151" if state == "done"
                    else "#9ca3af"
                )
                steps_html += f"""
                <div class="step-item">
                    <div class="step-circle" style="{style}">{symbol}</div>
                    <div class="step-label" style="color:{label_color}">{PO_STEP_LABELS[step]}</div>
                    <div class="step-time">{time_str}</div>
                </div>"""
            steps_html  += "</div>"
            steps_block  = steps_html
            progress_val = (current_idx + 1) / len(PO_STEPS)

        # ── Build invoice block as string ─────────────────────────────────
        if inv:
            inv_status  = inv["inv_status"]
            kind, label = INV_COLORS.get(inv_status, ("gray", inv_status.title()))
            bg_map = {
                "green": "#d1fae5", "yellow": "#fef3c7",
                "red":   "#fee2e2", "blue":   "#dbeafe", "gray": "#f3f4f6",
            }
            fg_map = {
                "green": "#065f46", "yellow": "#92400e",
                "red":   "#991b1b", "blue":   "#1e40af", "gray": "#374151",
            }
            bg, fg    = bg_map.get(kind, "#f3f4f6"), fg_map.get(kind, "#374151")
            inv_block = f"""
            <div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #f3f4f6">
                <div style="font-size:0.65rem;font-weight:700;color:#9ca3af;
                            text-transform:uppercase;letter-spacing:0.1em;
                            margin-bottom:0.5rem;">Payment Status</div>
                <div class="inv-strip" style="background:{bg}">
                    <span class="inv-strip-label" style="color:{fg}">{label}</span>
                    <span class="inv-strip-detail" style="color:{fg}">
                        {inv['invoice_number']} &nbsp;|&nbsp; &#8377;{inv['total']:,.2f}
                    </span>
                </div>
            </div>"""
        else:
            inv_block = """
            <div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #f3f4f6">
                <div style="font-size:0.65rem;font-weight:700;color:#9ca3af;
                            text-transform:uppercase;letter-spacing:0.1em;
                            margin-bottom:0.5rem;">Payment Status</div>
                <div class="inv-none">Invoice not yet generated.</div>
            </div>"""

        # ── Render entire card in ONE st.markdown call ────────────────────
        st.markdown(f"""
        <div class="track-card" style="--left:{left_color}">
            <div class="track-card-header">
                <div>
                    <div class="track-po-number">{po['po_number']}</div>
                    <div class="track-po-rfq">{po['rfq_title']}</div>
                    {vendor_line}
                </div>
                <div class="track-meta">
                    <div class="track-meta-item">
                        <div class="track-meta-label">Grand Total</div>
                        <div class="track-meta-value">&#8377;{po['grand_total']:,.2f}</div>
                    </div>
                    <div class="track-meta-item">
                        <div class="track-meta-label">Order Date</div>
                        <div class="track-meta-value">{str(po['po_date'])[:10]}</div>
                    </div>
                    <div>{_badge(po_status, badge_kind)}</div>
                </div>
            </div>
            {steps_block}
            {inv_block}
        </div>
        """, unsafe_allow_html=True)

        # Progress bar is a Streamlit widget — must be outside HTML
        if progress_val is not None:
            st.progress(progress_val)

        # ── Timeline expander ─────────────────────────────────────────────
        if history:
            with st.expander("View Full Timeline"):
                tl_html = ""
                for h in reversed(history):
                    step_label = PO_STEP_LABELS.get(h["status"], h["status"].title())
                    note_html  = f"<div class='tl-note'>{h['note']}</div>" if h["note"] else ""
                    tl_html   += f"""
                    <div class="timeline-row">
                        <div class="tl-dot"></div>
                        <div style="flex:1;min-width:0">
                            <div class="tl-label">{step_label}</div>
                            {note_html}
                            <div class="tl-by">Updated by: {h['updated_by'] or 'System'}</div>
                        </div>
                        <div class="tl-time">{str(h['created_at'])[:16]}</div>
                    </div>"""
                st.markdown(tl_html, unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="inv-none" style="margin-top:0.5rem">No tracking history yet.</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<div style='margin-bottom:0.8rem'></div>", unsafe_allow_html=True)


def show(user):
    role = user["role"]
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    conn = get_conn()

    # ── ADMIN / PROCUREMENT OFFICER / MANAGER ────────────────────────────────
    if role in ("admin", "procurement_officer", "manager"):
        st.markdown("""
        <div class="page-header">
            <div class="page-title">Order Tracking</div>
            <div class="page-sub">Monitor all purchase orders and delivery status across vendors</div>
        </div>
        """, unsafe_allow_html=True)

        vendors_list = conn.execute(
            "SELECT id, company_name FROM vendors WHERE status = 'active' ORDER BY company_name"
        ).fetchall()

        vendor_options = {"All Vendors": None}
        for v in vendors_list:
            vendor_options[v["company_name"]] = v["id"]

        section_header("Filter by Vendor")
        selected = st.selectbox(
            "Vendor", options=list(vendor_options.keys()),
            index=0, label_visibility="collapsed"
        )
        selected_vendor_id = vendor_options[selected]

        where_clause = "WHERE po.vendor_id = ?" if selected_vendor_id else ""
        params       = (selected_vendor_id,) if selected_vendor_id else ()

        purchase_orders = conn.execute(
            f"""
            SELECT
                po.id,
                po.po_number,
                po.status       AS po_status,
                po.grand_total,
                po.created_at   AS po_date,
                r.title         AS rfq_title,
                v.company_name  AS vendor_name
            FROM purchase_orders po
            JOIN quotations q ON q.id = po.quotation_id
            JOIN rfqs       r ON r.id = q.rfq_id
            JOIN vendors    v ON v.id = po.vendor_id
            {where_clause}
            ORDER BY po.created_at DESC
            """,
            params,
        ).fetchall()

        if not purchase_orders:
            st.markdown(
                '<div class="empty-state">No Purchase Orders found.</div>',
                unsafe_allow_html=True,
            )
            conn.close()
            return

        invoices = conn.execute(
            "SELECT i.po_id, i.invoice_number, i.total, i.status AS inv_status FROM invoices i"
        ).fetchall()
        invoice_map = {inv["po_id"]: inv for inv in invoices}

        tracking_rows = conn.execute(
            """
            SELECT pt.po_id, pt.status, pt.note, pt.created_at, u.name AS updated_by
            FROM po_tracking pt
            LEFT JOIN users u ON u.id = pt.updated_by
            ORDER BY pt.created_at ASC
            """
        ).fetchall()
        tracking_map = defaultdict(list)
        for t in tracking_rows:
            tracking_map[t["po_id"]].append(t)

        conn.close()

        section_header(f"All Orders &nbsp;—&nbsp; {len(purchase_orders)} total")
        render_pos(purchase_orders, invoice_map, tracking_map)
        return

    # ── VENDOR ───────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="page-header">
        <div class="page-title">Order Tracking</div>
        <div class="page-sub">Track the status of your purchase orders in real time</div>
    </div>
    """, unsafe_allow_html=True)

    vendor_row = conn.execute(
        "SELECT id FROM vendors WHERE user_id = ?", (user["id"],)
    ).fetchone()

    if not vendor_row:
        st.markdown(
            '<div class="empty-state">No vendor profile found for your account.</div>',
            unsafe_allow_html=True,
        )
        conn.close()
        return

    vendor_id = vendor_row["id"]

    # ── RFQ Deadline Alerts ───────────────────────────────────────────────────
    rfqs = conn.execute(
        """
        SELECT r.title, r.deadline,
               CAST(julianday(r.deadline) - julianday('now') AS INTEGER) AS days_left
        FROM rfqs r
        JOIN rfq_vendors rv ON rv.rfq_id = r.id
        WHERE rv.vendor_id = ? AND r.status = 'open'
        ORDER BY r.deadline ASC
        """,
        (vendor_id,),
    ).fetchall()

    if rfqs:
        section_header("RFQ Deadline Alerts")
        alerts_html = ""
        for rfq in rfqs:
            days = rfq["days_left"]
            if days is None or days < 0:
                cls = "alert-red"
                msg = f"{rfq['title']} — Deadline passed ({rfq['deadline']})"
            elif days == 0:
                cls = "alert-red"
                msg = f"{rfq['title']} — Due today"
            elif days <= 3:
                cls = "alert-yellow"
                msg = f"{rfq['title']} — {days} day(s) left (Deadline: {rfq['deadline']})"
            else:
                cls = "alert-green"
                msg = f"{rfq['title']} — {days} days left (Deadline: {rfq['deadline']})"
            alerts_html += f'<div class="{cls}">{msg}</div>'
        st.markdown(alerts_html, unsafe_allow_html=True)

    # ── Fetch POs ─────────────────────────────────────────────────────────────
    purchase_orders = conn.execute(
        """
        SELECT
            po.id,
            po.po_number,
            po.status       AS po_status,
            po.grand_total,
            po.created_at   AS po_date,
            r.title         AS rfq_title,
            r.quantity,
            q.unit_price,
            q.delivery_days
        FROM purchase_orders po
        JOIN quotations q ON q.id = po.quotation_id
        JOIN rfqs       r ON r.id = q.rfq_id
        WHERE po.vendor_id = ?
        ORDER BY po.created_at DESC
        """,
        (vendor_id,),
    ).fetchall()

    if not purchase_orders:
        st.markdown(
            '<div class="empty-state">No Purchase Orders yet.</div>',
            unsafe_allow_html=True,
        )
        conn.close()
        return

    invoices = conn.execute(
        """
        SELECT i.po_id, i.invoice_number, i.total, i.status AS inv_status
        FROM invoices i
        JOIN purchase_orders po ON po.id = i.po_id
        WHERE po.vendor_id = ?
        """,
        (vendor_id,),
    ).fetchall()
    invoice_map = {inv["po_id"]: inv for inv in invoices}

    tracking_rows = conn.execute(
        """
        SELECT pt.po_id, pt.status, pt.note, pt.created_at, u.name AS updated_by
        FROM po_tracking pt
        LEFT JOIN users u ON u.id = pt.updated_by
        ORDER BY pt.created_at ASC
        """
    ).fetchall()
    tracking_map = defaultdict(list)
    for t in tracking_rows:
        tracking_map[t["po_id"]].append(t)

    conn.close()

    section_header("Your Orders")
    render_pos(purchase_orders, invoice_map, tracking_map)