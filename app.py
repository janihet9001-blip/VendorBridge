import streamlit as st
import importlib
from database import init_db, get_conn, log_activity
from auth import show_auth_page

st.set_page_config(
    page_title="VendorBridge",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

if "user" not in st.session_state:
    st.session_state.user = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if st.session_state.user is None:
    show_auth_page()
    st.stop()

user: dict = st.session_state.user

# ── Role menus ───────────────────────────────────────────────────────────────
ROLE_MENUS: dict[str, list[str]] = {
    "admin": [
        "Dashboard", "Vendors", "RFQ", "Quotations",
        "Approvals", "Purchase Orders", "Invoices", "Reports", "Activity Logs", "Tracking",
    ],
    "procurement_officer": [
        "Dashboard", "Vendors", "RFQ", "Quotations",
        "Purchase Orders", "Invoices", "Reports",
    ],
    "manager": [
        "Dashboard", "Approvals", "Reports",
    ],
    "vendor": [
        "Dashboard", "My RFQs", "My Quotations", "My Purchase Orders", "Tracking",
    ],
}

HIDDEN_PAGES: list[str] = ["Submit Quotation"]

PAGE_MODULES: dict[str, str] = {
    "Dashboard":          "pages.dashboard",
    "Vendors":            "pages.vendors",
    "RFQ":                "pages.rfq",
    "Quotations":         "pages.quotations",
    "Approvals":          "pages.approvals",
    "Purchase Orders":    "pages.purchase_orders",
    "Invoices":           "pages.invoices",
    "Reports":            "pages.reports",
    "Activity Logs":      "pages.activity_logs",
    "My RFQs":            "pages.my_rfqs",
    "Submit Quotation":   "pages.submit_quotation",
    "My Quotations":      "pages.my_quotations",
    "My Purchase Orders": "pages.my_purchase_orders",
    "Tracking":           "pages.tracking",
}

NAV_ICONS: dict[str, str] = {
    "Dashboard":          "📊",
    "Vendors":            "🏢",
    "RFQ":                "📋",
    "Quotations":         "💬",
    "Approvals":          "✅",
    "Purchase Orders":    "📦",
    "Invoices":           "🧾",
    "Reports":            "📈",
    "Activity Logs":      "🗂️",
    "My RFQs":            "📋",
    "My Quotations":      "💬",
    "My Purchase Orders": "📦",
    "Tracking":           "🚚",
    "Logout":             "🚪",
}

role: str = user["role"]
menu_items: list[str] = ROLE_MENUS.get(role, ["Dashboard"])
all_valid_pages = menu_items + (HIDDEN_PAGES if role == "vendor" else [])

# ── Sidebar CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

[data-testid="stSidebarNav"] { display: none !important; }
#MainMenu { visibility: hidden !important; }
footer { visibility: hidden !important; }
header { visibility: hidden !important; }

[data-testid="stSidebar"] {
    background: #0b1120 !important;
    border-right: 1px solid rgba(108,99,255,0.15) !important;
}

[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    color: rgba(255,255,255,0.5) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    text-align: left !important;
    width: 100% !important;
    padding: 9px 14px !important;
    border-radius: 8px !important;
    margin: 1px 0 !important;
    transition: background 0.15s, color 0.15s !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,255,255,0.06) !important;
    color: #fff !important;
    border: none !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] .stButton > button:focus,
[data-testid="stSidebar"] .stButton > button:active,
[data-testid="stSidebar"] .stButton > button:focus-visible {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
    color: rgba(255,255,255,0.5) !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div {
    gap: 0px !important;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.07) !important;
    margin: 10px 0 !important;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
        <div style='padding:0.5rem 0 1.5rem'>
            <div style='font-family:DM Sans,sans-serif;font-size:18px;font-weight:700;
                        color:#fff;letter-spacing:-0.02em;'>VendorBridge</div>
            <div style='font-family:JetBrains Mono,monospace;font-size:10px;
                        color:rgba(255,255,255,.22);text-transform:uppercase;
                        letter-spacing:1.5px;margin-top:3px;'>Procurement ERP</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown(
        f"<div style='font-family:DM Sans,sans-serif;font-size:13px;font-weight:600;"
        f"color:#fff;margin-bottom:2px;'>{user['name']}</div>"
        f"<div style='font-family:JetBrains Mono,monospace;font-size:10px;"
        f"color:rgba(255,255,255,.25);text-transform:uppercase;letter-spacing:1px;"
        f"margin-bottom:14px;'>{role.replace('_', ' ')}</div>",
        unsafe_allow_html=True,
    )
    st.divider()

    for item in menu_items:
        if item in HIDDEN_PAGES:
            continue
        icon = NAV_ICONS.get(item, "·")
        is_active = st.session_state.current_page == item

        if is_active:
            st.markdown(f"""
                <div style='
                    background: linear-gradient(135deg, rgba(108,99,255,0.2), rgba(139,92,246,0.1));
                    border-left: 3px solid #6c63ff;
                    border-radius: 8px;
                    padding: 9px 14px;
                    color: #fff;
                    font-family: DM Sans, sans-serif;
                    font-size: 13px;
                    font-weight: 600;
                    margin: 1px 0;
                    cursor: default;
                '>{icon}&nbsp;&nbsp;{item}</div>
            """, unsafe_allow_html=True)
        else:
            if st.button(f"{icon}  {item}", key=f"nav_{item}", use_container_width=True):
                st.session_state.current_page = item
                st.rerun()

    st.divider()
    if st.button(f"{NAV_ICONS['Logout']}  Logout", use_container_width=True, key="logout_main"):
        log_activity(user["id"], "Logout", "Auth", f"User {user['email']} logged out")
        st.session_state.clear()
        st.rerun()

# ── Page guard ────────────────────────────────────────────────────────────────
if st.session_state.current_page not in all_valid_pages:
    st.session_state.current_page = menu_items[0]

current_page: str = st.session_state.current_page

# ── Dynamic routing ───────────────────────────────────────────────────────────
module_path = PAGE_MODULES.get(current_page)
if module_path:
    try:
        page_module = importlib.import_module(module_path)
        page_module.show(user)
    except ModuleNotFoundError:
        st.info(f"**{current_page}** — this page is not yet implemented.")
    except Exception as exc:
        st.error(f"Error loading page **{current_page}**: {exc}")
        st.exception(exc)
else:
    st.error(f"No route defined for page: {current_page}")