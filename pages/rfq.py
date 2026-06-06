import streamlit as st
from database import get_conn, log_activity
from datetime import date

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

/* ── Page header ── */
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

/* ── Section label ── */
.vb-section {
    font-size: 0.72rem; font-weight: 700; color: #6c63ff;
    letter-spacing: 0.12em; text-transform: uppercase;
    display: flex; align-items: center; gap: 0.6rem; margin: 1.8rem 0 1rem;
}
.vb-section::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(108,99,255,0.3), transparent);
}

/* ── RFQ card ── */
.vb-rfq-card {
    background: #fff; border-radius: 16px; padding: 1.4rem 1.6rem;
    margin-bottom: 0.5rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
    border-left: 4px solid var(--card-accent, #6c63ff);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.vb-rfq-card:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(108,99,255,0.12); }
.card-top  { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 1rem; }
.card-title { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1rem; font-weight: 700; color: #111827; }
.card-meta  { font-size: 0.74rem; color: #9ca3af; margin-top: 0.2rem; }
.info-grid  { display: grid; grid-template-columns: repeat(3,1fr); gap: 0.9rem; }
.info-label { font-size: 0.65rem; font-weight: 700; color: #d1d5db; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.2rem; }
.info-value { font-size: 0.83rem; color: #374151; font-weight: 500; line-height: 1.4; }

/* ── Vendor block (separate markdown) ── */
.vendors-block {
    background: #fafbff; border-radius: 10px; padding: 0.8rem 1rem;
    border: 1px solid #ede9fe; margin-top: 1rem;
}
.vendors-title {
    font-size: 0.65rem; font-weight: 700; color: #9ca3af;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.5rem;
}
.vendor-row {
    display: flex; align-items: center; gap: 0.7rem;
    padding: 0.45rem 0; border-bottom: 1px solid #f3f4f6;
    font-size: 0.82rem; color: #374151;
}
.vendor-row:last-child { border-bottom: none; }
.vendor-dot  { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.dot-done    { background: #10b981; box-shadow: 0 0 0 3px rgba(16,185,129,0.12); }
.dot-pending { background: #f59e0b; box-shadow: 0 0 0 3px rgba(245,158,11,0.12); }
.dot-none    { background: #d1d5db; }
.vendor-label { font-size: 0.72rem; color: #9ca3af; margin-left: auto; }

/* ── Badges ── */
.badge { display: inline-block; padding: 4px 12px; border-radius: 20px;
    font-size: 0.68rem; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase; }
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-red    { background: #fee2e2; color: #991b1b; }
.badge-yellow { background: #fef3c7; color: #92400e; }
.badge-gray   { background: #f3f4f6; color: #6b7280; }

/* ── Empty state ── */
.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 3rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem;
}

/* ══════════════════════════════════
   STREAMLIT WIDGET OVERRIDES — force light theme
   Use both attribute selectors and nth-child tricks
   to override Streamlit's injected dark styles.
══════════════════════════════════ */

/* All input / textarea / select backgrounds */
input, textarea,
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stDateInput input,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    background: #ffffff !important;
    background-color: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.84rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
input:focus, textarea:focus {
    border-color: #6c63ff !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.12) !important;
    outline: none !important;
}

/* Baseweb input containers */
[data-baseweb="base-input"],
[data-baseweb="input"],
[data-baseweb="textarea"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border-radius: 10px !important;
    border: 1px solid #e5e7eb !important;
}

/* Number input wrapper */
[data-testid="stNumberInput"] > div {
    background: #ffffff !important;
    border-radius: 10px !important;
}

/* Date input */
[data-testid="stDateInput"] > div > div {
    background: #ffffff !important;
    border-radius: 10px !important;
}

/* Select / multiselect */
[data-baseweb="select"] > div,
[data-baseweb="popover"] {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important;
    color: #111827 !important;
}
[data-baseweb="select"] [data-testid="stMarkdownContainer"] { color: #111827 !important; }
span[data-baseweb="tag"] {
    background: rgba(108,99,255,0.1) !important;
    color: #6c63ff !important; border-radius: 6px !important;
}

/* Labels */
.stTextInput > label, .stTextArea > label,
.stSelectbox > label, .stNumberInput > label,
.stDateInput > label, .stMultiSelect > label,
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] p {
    color: #6b7280 !important; font-size: 0.78rem !important; font-weight: 600 !important;
}

/* Buttons */
button[kind="primary"], [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important; border-radius: 8px !important;
    color: #ffffff !important; font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 4px 15px rgba(108,99,255,0.35) !important;
    transition: all 0.2s ease !important;
}
button[kind="primary"]:hover { transform: translateY(-1px) !important; box-shadow: 0 6px 20px rgba(108,99,255,0.45) !important; }
.stButton > button {
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 8px !important; color: #374151 !important;
    font-weight: 500 !important; box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stButton > button:hover { border-color: #6c63ff !important; color: #6c63ff !important; }

/* Form container */
[data-testid="stForm"] {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 14px !important;
    padding: 1.4rem !important;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07) !important;
}

div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }
hr { border-color: #f3f4f6 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""


def _badge(status):
    mapping = {"open": "green", "closed": "red", "cancelled": "yellow"}
    kind = mapping.get(status.lower(), "gray")
    return f'<span class="badge badge-{kind}">{status.upper()}</span>'


def _dot_class(q_status, has_quotation):
    if q_status == "approved":
        return "dot-done"
    elif has_quotation:
        return "dot-pending"
    return "dot-none"


def show(user):
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <div class="page-header-title">📋 Request for Quotation</div>
        <div class="page-header-sub">Manage RFQs and vendor assignments</div>
    </div>
    """, unsafe_allow_html=True)

    conn = get_conn()

    st.markdown('<div class="vb-section">📂&nbsp;All RFQs</div>', unsafe_allow_html=True)

    rfqs = conn.execute(
        """SELECT r.*, u.name as creator_name FROM rfqs r
           LEFT JOIN users u ON r.created_by = u.id
           ORDER BY r.created_at DESC"""
    ).fetchall()

    if not rfqs:
        st.markdown('<div class="empty-state">📭 No RFQs found.</div>', unsafe_allow_html=True)
    else:
        accent_map = {"open": "#10b981", "closed": "#ef4444", "cancelled": "#f59e0b"}

        for rfq in rfqs:
            vendors_assigned = conn.execute(
                """SELECT v.company_name, v.name, q.id as quotation_id, q.status as q_status
                   FROM rfq_vendors rv
                   JOIN vendors v ON rv.vendor_id = v.id
                   LEFT JOIN quotations q ON q.rfq_id = rv.rfq_id AND q.vendor_id = rv.vendor_id
                   WHERE rv.rfq_id = ?""",
                (rfq["id"],),
            ).fetchall()

            accent       = accent_map.get(rfq["status"], "#6c63ff")
            created_date = str(rfq["created_at"])[:10] if rfq["created_at"] else "—"

            # ── Card top (no vendor HTML inside) ──────────────────────────────
            st.markdown(f"""
            <div class="vb-rfq-card" style="--card-accent:{accent}; margin-bottom:0;">
                <div class="card-top">
                    <div>
                        <div class="card-title">{rfq['title']}</div>
                        <div class="card-meta">Created by {rfq['creator_name']} &nbsp;&middot;&nbsp; {created_date}</div>
                    </div>
                    {_badge(rfq['status'])}
                </div>
                <div class="info-grid">
                    <div>
                        <div class="info-label">Description</div>
                        <div class="info-value">{rfq['description'] or '&mdash;'}</div>
                    </div>
                    <div>
                        <div class="info-label">Quantity</div>
                        <div class="info-value">{rfq['quantity']}</div>
                    </div>
                    <div>
                        <div class="info-label">Deadline</div>
                        <div class="info-value">{rfq['deadline'] or '&mdash;'}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # ── Vendor block rendered SEPARATELY (avoids Streamlit escaping) ──
            if vendors_assigned:
                vendor_rows_html = ""
                for vrow in vendors_assigned:
                    qs       = vrow["q_status"] or "none"
                    dot_cls  = _dot_class(qs, vrow["quotation_id"])
                    qs_label = qs if qs != "none" else "No quotation"
                    vendor_rows_html += (
                        f'<div class="vendor-row">'
                        f'<span class="vendor-dot {dot_cls}"></span>'
                        f'{vrow["company_name"]}'
                        f'<span class="vendor-label">{qs_label}</span>'
                        f'</div>'
                    )
                st.markdown(
                    f'<div class="vendors-block" style="border-radius:0 0 12px 12px;margin-bottom:1rem;">'
                    f'<div class="vendors-title">Assigned Vendors ({len(vendors_assigned)})</div>'
                    f'{vendor_rows_html}'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown("<div style='margin-bottom:1rem'></div>", unsafe_allow_html=True)

    # ── Create RFQ ────────────────────────────────────────────────────────────
    if user["role"] in ("procurement_officer", "admin"):
        st.markdown('<div class="vb-section">➕&nbsp;Create New RFQ</div>', unsafe_allow_html=True)

        active_vendors = conn.execute(
            "SELECT id, company_name, name FROM vendors WHERE status='active' ORDER BY company_name"
        ).fetchall()

        if not active_vendors:
            st.warning("No active vendors available.")
        else:
            vendor_options    = {f"{v['company_name']} ({v['name']})": v["id"] for v in active_vendors}
            all_vendor_labels = list(vendor_options.keys())

            with st.form("create_rfq_form"):
                c1, c2 = st.columns(2)
                with c1:
                    title    = st.text_input("RFQ Title *")
                    quantity = st.number_input("Quantity *", min_value=1, step=1)
                with c2:
                    deadline = st.date_input("Deadline *", min_value=date.today())
                description     = st.text_area("Description", height=80)
                selected_labels = st.multiselect(
                    "Assign Vendors *",
                    options=all_vendor_labels,
                    default=all_vendor_labels,
                    help="All active vendors pre-selected. Remove any to exclude.",
                )
                if st.form_submit_button("Create RFQ", type="primary"):
                    if not title.strip():
                        st.error("RFQ Title is required.")
                    elif not selected_labels:
                        st.error("Assign at least one vendor.")
                    else:
                        cur = conn.execute(
                            "INSERT INTO rfqs (title,description,quantity,deadline,status,created_by,created_at) "
                            "VALUES (?,?,?,?,'open',?,datetime('now'))",
                            (title.strip(), description.strip(), quantity, str(deadline), user["id"]),
                        )
                        rfq_id = cur.lastrowid
                        for label in selected_labels:
                            conn.execute(
                                "INSERT INTO rfq_vendors (rfq_id,vendor_id) VALUES (?,?)",
                                (rfq_id, vendor_options[label]),
                            )
                        conn.commit()
                        log_activity(user["id"], "Created RFQ", "RFQ",
                                     f"'{title.strip()}' with {len(selected_labels)} vendors")
                        st.success(f"✅ RFQ '{title.strip()}' created successfully.")
                        st.rerun()
    else:
        st.markdown(
            '<div style="background:#ede9fe;border-left:3px solid #6c63ff;border-radius:0 10px 10px 0;'
            'padding:0.8rem 1.1rem;color:#4c1d95;font-size:0.83rem;margin-bottom:1rem;">'
            'ℹ️ Only Procurement Officers and Admins can create RFQs.</div>',
            unsafe_allow_html=True,
        )

    conn.close()