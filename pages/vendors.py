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

/* ── Vendor card ── */
.vb-card {
    background: #ffffff;
    border-radius: 18px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.08), 0 1px 3px rgba(0,0,0,0.05);
    border: 1px solid rgba(108,99,255,0.08);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.vb-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 32px rgba(108,99,255,0.14), 0 2px 8px rgba(0,0,0,0.06);
}
.vb-card .accent-bar {
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: var(--accent-grad, linear-gradient(90deg,#6c63ff,#8b5cf6));
    border-radius: 18px 18px 0 0;
}

/* ── Card header ── */
.card-header {
    display: flex; align-items: flex-start;
    justify-content: space-between; margin-bottom: 1.1rem;
}
.card-company {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1rem; font-weight: 700; color: #111827;
}
.card-contact { font-size: 0.76rem; color: #9ca3af; margin-top: 0.2rem; }

/* ── Info grid ── */
.info-grid {
    display: grid; grid-template-columns: repeat(3, 1fr);
    gap: 0.9rem; margin-bottom: 0.5rem;
}
.info-label {
    font-size: 0.65rem; font-weight: 700; color: #d1d5db;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.2rem;
}
.info-value { font-size: 0.82rem; color: #374151; font-weight: 500; line-height: 1.4; word-break: break-all; }

/* ── Badges ── */
.badge {
    display: inline-block; padding: 4px 12px; border-radius: 20px;
    font-size: 0.68rem; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase;
}
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-yellow { background: #fef3c7; color: #92400e; }
.badge-red    { background: #fee2e2; color: #991b1b; }
.badge-blue   { background: #dbeafe; color: #1e40af; }
.badge-gray   { background: #f3f4f6; color: #6b7280; }

/* ── Rejection box ── */
.reject-box {
    background: #fff5f5; border: 1px solid #fecaca;
    border-radius: 10px; padding: 0.9rem 1.1rem; margin-top: 0.8rem;
}
.reject-label {
    font-size: 0.65rem; font-weight: 700; color: #f87171;
    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.3rem;
}
.reject-reason { font-size: 0.82rem; color: #dc2626; line-height: 1.5; }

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

/* ══════════════════════════════════
   STREAMLIT WIDGET OVERRIDES
══════════════════════════════════ */
input, textarea,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input {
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
[data-baseweb="base-input"],
[data-baseweb="input"],
[data-baseweb="textarea"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border-radius: 10px !important;
    border: 1px solid #e5e7eb !important;
}

.stTextInput > label, .stTextArea > label,
.stSelectbox > label, .stNumberInput > label,
.stDateInput > label, .stMultiSelect > label,
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] p {
    color: #6b7280 !important; font-size: 0.78rem !important; font-weight: 600 !important;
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

/* Expander */
.stExpander {
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 12px !important; box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stExpander summary { color: #374151 !important; font-size: 0.83rem !important; }

/* Form */
[data-testid="stForm"] {
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 12px !important; padding: 1.2rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}

div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }
hr { border-color: #f3f4f6 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""


# ── Helpers ───────────────────────────────────────────────────────────────
def _badge(status):
    mapping = {
        "active":   ("badge-green",  "Active"),
        "pending":  ("badge-yellow", "Pending"),
        "rejected": ("badge-red",    "Rejected"),
        "inactive": ("badge-gray",   "Inactive"),
    }
    cls, label = mapping.get(status, ("badge-gray", status.capitalize()))
    return f'<span class="badge {cls}">{label}</span>'


def _accent_for_status(status):
    return {
        "active":   "linear-gradient(90deg,#10b981,#06b6d4)",
        "pending":  "linear-gradient(90deg,#f59e0b,#f97316)",
        "rejected": "linear-gradient(90deg,#ef4444,#f43f5e)",
        "inactive": "linear-gradient(90deg,#64748b,#94a3b8)",
    }.get(status, "linear-gradient(90deg,#6c63ff,#8b5cf6)")


def section_header(icon, title):
    st.markdown(
        f'<div class="vb-section">{icon}&nbsp;{title}</div>',
        unsafe_allow_html=True,
    )


# ── Vendor card renderer ──────────────────────────────────────────────────
def _vendor_card(vendor, conn, user, tab):
    accent = _accent_for_status(vendor["status"])

    st.markdown(f"""
    <div class="vb-card" style="--accent-grad:{accent};">
        <div class="accent-bar"></div>
        <div class="card-header">
            <div>
                <div class="card-company">{vendor['company_name']}</div>
                <div class="card-contact">{vendor['name']} &nbsp;·&nbsp; {vendor['category'] or '—'}</div>
            </div>
            {_badge(vendor['status'])}
        </div>
        <div class="info-grid">
            <div>
                <div class="info-label">Email</div>
                <div class="info-value">{vendor['email'] or '—'}</div>
            </div>
            <div>
                <div class="info-label">GST</div>
                <div class="info-value">{vendor['gst_number'] or '—'}</div>
            </div>
            <div>
                <div class="info-label">Phone</div>
                <div class="info-value">{vendor['phone'] or '—'}</div>
            </div>
            <div>
                <div class="info-label">Address</div>
                <div class="info-value">{vendor['address'] or '—'}</div>
            </div>
            <div>
                <div class="info-label">Registered</div>
                <div class="info-value">{str(vendor['created_at'])[:10] if vendor['created_at'] else '—'}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tab-specific actions ──────────────────────────────────────────────
    if tab == "pending":
        col_a, col_b = st.columns([1, 2])
        with col_a:
            if st.button("✅ Approve", key=f"approve_{vendor['id']}", type="primary"):
                conn.execute("UPDATE vendors SET status='active' WHERE id=?", (vendor["id"],))
                conn.commit()
                log_activity(user["id"], f"Approved vendor: {vendor['company_name']}", "vendors")
                st.success(f"{vendor['company_name']} approved.")
                st.rerun()
        with col_b:
            reason = st.text_input(
                "Rejection reason",
                key=f"rej_reason_{vendor['id']}",
                placeholder="Required to reject",
            )
            if st.button("🚫 Reject", key=f"reject_{vendor['id']}"):
                if not reason.strip():
                    st.warning("Enter a rejection reason.")
                else:
                    conn.execute(
                        "UPDATE vendors SET status='rejected', reject_reason=? WHERE id=?",
                        (reason.strip(), vendor["id"]),
                    )
                    conn.commit()
                    log_activity(user["id"], f"Rejected vendor: {vendor['company_name']}", "vendors", reason)
                    st.rerun()

    elif tab == "active":
        with st.expander("✏️ Edit details"):
            with st.form(key=f"edit_{vendor['id']}"):
                c1, c2 = st.columns(2)
                with c1:
                    new_name    = st.text_input("Contact Name", value=vendor["name"] or "")
                    new_company = st.text_input("Company Name", value=vendor["company_name"] or "")
                    new_gst     = st.text_input("GST Number",   value=vendor["gst_number"] or "")
                with c2:
                    new_cat   = st.text_input("Category", value=vendor["category"] or "")
                    new_email = st.text_input("Email",    value=vendor["email"] or "")
                    new_phone = st.text_input("Phone",    value=vendor["phone"] or "")
                if st.form_submit_button("💾 Save Changes"):
                    conn.execute(
                        "UPDATE vendors SET name=?,company_name=?,gst_number=?,category=?,email=?,phone=? WHERE id=?",
                        (new_name, new_company, new_gst, new_cat, new_email, new_phone, vendor["id"]),
                    )
                    conn.commit()
                    log_activity(user["id"], f"Updated vendor: {new_company}", "vendors")
                    st.success("Changes saved.")
                    st.rerun()

        if st.button("⏸ Deactivate", key=f"deact_{vendor['id']}"):
            conn.execute("UPDATE vendors SET status='inactive' WHERE id=?", (vendor["id"],))
            conn.commit()
            log_activity(user["id"], f"Deactivated vendor: {vendor['company_name']}", "vendors")
            st.rerun()

    elif tab == "rejected":
        reason_txt = vendor["reject_reason"] or "No reason provided"
        st.markdown(f"""
        <div class="reject-box">
            <div class="reject-label">Rejection Reason</div>
            <div class="reject-reason">{reason_txt}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("↩️ Re-approve", key=f"reapprove_{vendor['id']}"):
            conn.execute(
                "UPDATE vendors SET status='active', reject_reason=NULL WHERE id=?",
                (vendor["id"],),
            )
            conn.commit()
            log_activity(user["id"], f"Re-approved vendor: {vendor['company_name']}", "vendors")
            st.rerun()


# ══════════════════════════════════════════════════════════════════
#  Main entry point
# ══════════════════════════════════════════════════════════════════
def show(user):
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <div class="page-header-title">🏢 Vendor Management</div>
        <div class="page-header-sub">Review, approve, and manage all registered vendors</div>
    </div>
    """, unsafe_allow_html=True)

    conn = get_conn()

    tab1, tab2, tab3 = st.tabs(["⏳ Pending", "✅ Active", "🚫 Rejected / Inactive"])

    with tab1:
        section_header("⏳", "Awaiting Approval")
        pending = conn.execute(
            "SELECT * FROM vendors WHERE status='pending' ORDER BY created_at DESC"
        ).fetchall()
        if not pending:
            st.markdown('<div class="info-banner">No pending vendors at this time.</div>', unsafe_allow_html=True)
        else:
            for v in pending:
                _vendor_card(v, conn, user, "pending")

    with tab2:
        section_header("✅", "Active Vendors")
        search = st.text_input(
            "Search vendors",
            key="vendor_search",
            placeholder="Filter by name, company, or category…",
        )
        q      = "SELECT * FROM vendors WHERE status='active'"
        params = []
        if search:
            q     += " AND (name LIKE ? OR company_name LIKE ? OR category LIKE ?)"
            like   = f"%{search}%"
            params = [like, like, like]
        q += " ORDER BY company_name ASC"
        active = conn.execute(q, params).fetchall()
        if not active:
            st.markdown('<div class="empty-state">No active vendors found.</div>', unsafe_allow_html=True)
        else:
            for v in active:
                _vendor_card(v, conn, user, "active")

    with tab3:
        section_header("🚫", "Rejected / Inactive")
        rejected = conn.execute(
            "SELECT * FROM vendors WHERE status IN ('rejected','inactive') ORDER BY created_at DESC"
        ).fetchall()
        if not rejected:
            st.markdown('<div class="empty-state">No rejected or inactive vendors.</div>', unsafe_allow_html=True)
        else:
            for v in rejected:
                _vendor_card(v, conn, user, "rejected")

    conn.close()