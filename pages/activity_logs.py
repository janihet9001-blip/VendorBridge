import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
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

/* Filter card */
.filter-card {
    background: #ffffff; border-radius: 16px; padding: 1.3rem 1.5rem;
    margin-bottom: 1.5rem; border: 1px solid rgba(108,99,255,0.08);
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
}

/* Activity table */
.vb-table-wrap {
    background: #ffffff; border-radius: 16px; overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08); margin-bottom: 1rem;
}
.vb-table-wrap table { width: 100%; border-collapse: collapse; }
.vb-table-wrap thead tr { background: #fafbff; border-bottom: 2px solid #ede9fe; }
.vb-table-wrap thead th { padding: 0.85rem 1.2rem; text-align: left; color: #6c63ff; font-size: 0.68rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }
.vb-table-wrap tbody tr { border-bottom: 1px solid #f3f4f6; transition: background 0.15s; }
.vb-table-wrap tbody tr:last-child { border-bottom: none; }
.vb-table-wrap tbody tr:hover { background: #fafbff; }
.vb-table-wrap tbody td { padding: 0.85rem 1.2rem; font-size: 0.83rem; color: #374151; vertical-align: top; }

.badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 0.67rem; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase; }
.badge-purple { background: #ede9fe; color: #6c63ff; }
.badge-blue   { background: #dbeafe; color: #1e40af; }
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-yellow { background: #fef3c7; color: #92400e; }
.badge-gray   { background: #f3f4f6; color: #6b7280; }

.act-action { font-weight: 600; color: #111827; font-size: 0.84rem; }
.act-detail { font-size: 0.74rem; color: #9ca3af; margin-top: 2px; line-height: 1.4; }
.act-time   { font-size: 0.74rem; color: #9ca3af; white-space: nowrap; }

.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 3rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem;
}
.access-denied {
    background: #fff5f5; border: 1px solid #fecaca; border-radius: 16px;
    padding: 2rem; text-align: center; color: #dc2626; font-size: 0.9rem;
    font-weight: 500;
}

/* Streamlit overrides */
input, textarea,
[data-baseweb="input"] input,
[data-testid="stTextInput"] input,
[data-testid="stDateInput"] input {
    background: #ffffff !important; background-color: #ffffff !important;
    color: #111827 !important; border: 1px solid #e5e7eb !important;
    border-radius: 10px !important; font-family: 'Inter', sans-serif !important;
    font-size: 0.84rem !important; box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
[data-baseweb="base-input"], [data-baseweb="input"] {
    background: #ffffff !important; background-color: #ffffff !important;
    border-radius: 10px !important; border: 1px solid #e5e7eb !important;
}
[data-baseweb="select"] > div { background: #ffffff !important; border: 1px solid #e5e7eb !important; border-radius: 10px !important; color: #111827 !important; }
span[data-baseweb="tag"] { background: rgba(108,99,255,0.1) !important; color: #6c63ff !important; border-radius: 6px !important; }
.stTextInput > label, .stSelectbox > label, .stMultiSelect > label,
.stDateInput > label, [data-testid="stWidgetLabel"] label, [data-testid="stWidgetLabel"] p {
    color: #6b7280 !important; font-size: 0.78rem !important; font-weight: 600 !important;
}
.stMultiSelect > div > div { background: #ffffff !important; border: 1px solid #e5e7eb !important; border-radius: 10px !important; }
[data-testid="stDateInput"] > div > div { background: #ffffff !important; border-radius: 10px !important; }

button[kind="primary"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important; border-radius: 8px !important; color: #ffffff !important;
    font-weight: 600 !important; box-shadow: 0 4px 15px rgba(108,99,255,0.35) !important;
}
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

MODULE_BADGE = {
    "RFQ":            "badge-purple",
    "Invoices":       "badge-blue",
    "vendors":        "badge-green",
    "Purchase Orders":"badge-yellow",
    "Reports":        "badge-gray",
}

def _module_badge(module):
    cls = MODULE_BADGE.get(module, "badge-gray")
    return f'<span class="badge {cls}">{module}</span>'

def _role_badge(role):
    mapping = {"admin": "badge-purple", "procurement_officer": "badge-blue", "vendor": "badge-green", "manager": "badge-yellow"}
    cls = mapping.get(role, "badge-gray")
    return f'<span class="badge {cls}">{role.replace("_"," ").title()}</span>'


def show(user):
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <div class="page-header-title">Activity Logs</div>
        <div class="page-header-sub">Full audit trail of all system actions</div>
    </div>
    """, unsafe_allow_html=True)

    if user.get('role') != 'admin':
        st.markdown('<div class="access-denied">This page is only accessible to administrators.</div>', unsafe_allow_html=True)
        return

    conn    = get_conn()
    cursor  = conn.cursor()

    # ── Filters ───────────────────────────────────────────────────────────────
    st.markdown('<div class="vb-section">Filters</div>', unsafe_allow_html=True)

    cursor.execute("SELECT DISTINCT module FROM activity_logs ORDER BY module")
    modules = [row[0] for row in cursor.fetchall()]

    cursor.execute("""
        SELECT DISTINCT u.id, u.name FROM users u
        JOIN activity_logs al ON u.id = al.user_id ORDER BY u.name
    """)
    users_list = cursor.fetchall()
    user_dict  = {u[0]: u[1] for u in users_list}

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        module_filter = st.multiselect("Filter by Module", modules, default=None)
    with col2:
        user_filter_ids = st.multiselect(
            "Filter by User",
            options=[u[0] for u in users_list],
            format_func=lambda x: user_dict[x],
            default=None,
        )
    with col3:
        date_from = st.date_input("From Date", value=datetime.now() - timedelta(days=30))
    with col4:
        date_to = st.date_input("To Date", value=datetime.now())

    # ── Query ─────────────────────────────────────────────────────────────────
    query  = """
        SELECT al.id, al.created_at, u.name AS user_name, u.role,
               al.action, al.module, al.details
        FROM activity_logs al
        JOIN users u ON al.user_id = u.id
        WHERE al.created_at >= ? AND al.created_at <= ?
    """
    params = [f"{date_from} 00:00:00", f"{date_to} 23:59:59"]

    if module_filter:
        query += f" AND al.module IN ({','.join(['?']*len(module_filter))})"
        params.extend(module_filter)
    if user_filter_ids:
        query += f" AND al.user_id IN ({','.join(['?']*len(user_filter_ids))})"
        params.extend(user_filter_ids)

    query += " ORDER BY al.created_at DESC"
    cursor.execute(query, params)
    activities = cursor.fetchall()

    # ── Table ─────────────────────────────────────────────────────────────────
    st.markdown('<div class="vb-section">Activity History</div>', unsafe_allow_html=True)

    if activities:
        rows_html = "".join(f"""
        <tr>
            <td class="act-time">{str(row[1])[5:16]}<br><span style="color:#d1d5db;font-size:.7rem">{str(row[1])[:4]}</span></td>
            <td><span style="font-weight:600;color:#111827;font-size:.84rem">{row[2]}</span><br>{_role_badge(row[3])}</td>
            <td><div class="act-action">{row[4]}</div><div class="act-detail">{row[6] or ''}</div></td>
            <td>{_module_badge(row[5])}</td>
        </tr>""" for row in activities)

        st.markdown(f"""
        <div class="vb-table-wrap"><table>
            <thead><tr>
                <th>Timestamp</th><th>User</th><th>Action</th><th>Module</th>
            </tr></thead>
            <tbody>{rows_html}</tbody>
        </table></div>""", unsafe_allow_html=True)

        # Export
        st.markdown('<div class="vb-section">Export</div>', unsafe_allow_html=True)
        df = pd.DataFrame(activities, columns=['ID','Timestamp','User','Role','Action','Module','Details']).drop('ID', axis=1)
        st.download_button(
            label="Download Activity Logs as CSV",
            data=df.to_csv(index=False),
            file_name=f"activity_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )
    else:
        st.markdown('<div class="empty-state">No activity logs found for the selected filters.</div>', unsafe_allow_html=True)

    conn.close()