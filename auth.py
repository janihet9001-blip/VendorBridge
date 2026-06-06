import hashlib
import streamlit as st
from database import get_conn, log_activity


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ---------------------------------------------------------------------------
# Auth operations
# ---------------------------------------------------------------------------

def login(email: str, password: str):
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?",
            (email.strip().lower(), hash_password(password)),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def signup_user(name: str, email: str, password: str, role: str) -> tuple[bool, str]:
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (name.strip(), email.strip().lower(), hash_password(password), role),
        )
        conn.commit()
        return True, "Account created successfully."
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            return False, "An account with that e-mail already exists."
        return False, f"Error: {exc}"
    finally:
        conn.close()


def signup_vendor(
    user_id: int,
    company_name: str,
    phone: str,
    category: str,
    gst: str,
    address: str,
) -> tuple[bool, str]:
    conn = get_conn()
    try:
        user_row = conn.execute(
            "SELECT name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        name = user_row["name"] if user_row else ""
        email = user_row["email"] if user_row else ""

        conn.execute(
            """
            INSERT INTO vendors
                (name, email, phone, company_name, category, gst_number, address, status, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'active', ?)
            """,
            (name, email, phone.strip(), company_name.strip(), category.strip(),
             gst.strip(), address.strip(), user_id),
        )
        conn.commit()
        log_activity(user_id, "Vendor registered", "Vendors", company_name)
        return True, "Vendor account created successfully."
    except Exception as exc:
        return False, f"Error: {exc}"
    finally:
        conn.close()


def check_vendor_status(user_id: int) -> str | None:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT status FROM vendors WHERE user_id = ?", (user_id,)
        ).fetchone()
        return row["status"] if row else None
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Beautiful Login Card UI with Purple/Indigo Theme
# ---------------------------------------------------------------------------

def show_auth_page():
    # Custom CSS with the color scheme from your Order Tracking UI
    st.markdown("""
        <style>
        /* Hide default Streamlit padding */
        .main > div {
            padding-top: 0rem;
        }
        
        /* Center the card container */
        .auth-container {
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 90vh;
        }
        
        /* Modern card styling */
        .auth-card {
            background: white;
            border-radius: 28px;
            padding: 2rem 2rem 2.5rem 2rem;
            box-shadow: 0 20px 40px rgba(108, 99, 255, 0.12);
            max-width: 500px;
            width: 100%;
            margin: 0 auto;
            transition: all 0.2s ease;
            border: 1px solid rgba(108, 99, 255, 0.1);
        }
        
        /* Logo and title section */
        .auth-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        
        .auth-icon {
            font-size: 3rem;
            margin-bottom: 0.5rem;
        }
        
        .auth-title {
            font-size: 1.8rem;
            font-weight: 700;
            margin: 0;
            background: linear-gradient(135deg, #6c63ff 0%, #8b5cf6 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        .auth-subtitle {
            color: #6b7280;
            font-size: 0.85rem;
            margin-top: 0.25rem;
        }
        
        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 0.5rem;
            background-color: #f3f4f6;
            border-radius: 16px;
            padding: 0.3rem;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 14px;
            padding: 0.5rem 1rem;
            font-weight: 500;
            color: #4b5563;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #6c63ff 0%, #8b5cf6 100%);
            color: white;
            box-shadow: 0 2px 8px rgba(108, 99, 255, 0.25);
        }
        
        /* Form styling */
        .stForm {
            margin-top: 0.5rem;
        }
        
        /* Input field styling */
        .stTextInput > div > div > input {
            border-radius: 12px;
            border: 1.5px solid #e5e7eb;
            padding: 0.7rem 1rem;
            font-size: 0.9rem;
            transition: all 0.2s ease;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #6c63ff;
            box-shadow: 0 0 0 3px rgba(108, 99, 255, 0.1);
        }
        
        .stTextArea > div > div > textarea {
            border-radius: 12px;
            border: 1.5px solid #e5e7eb;
            transition: all 0.2s ease;
        }
        
        .stTextArea > div > div > textarea:focus {
            border-color: #6c63ff;
            box-shadow: 0 0 0 3px rgba(108, 99, 255, 0.1);
        }
        
        .stSelectbox > div > div {
            border-radius: 12px;
            border: 1.5px solid #e5e7eb;
        }
        
        /* Button styling */
        .stButton > button {
            background: linear-gradient(135deg, #6c63ff 0%, #8b5cf6 100%);
            color: white;
            border: none;
            border-radius: 14px;
            padding: 0.7rem 1rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        
        .stButton > button:hover {
            background: linear-gradient(135deg, #5b52e0 0%, #7c3aed 100%);
            transform: translateY(-1px);
            box-shadow: 0 8px 20px rgba(108, 99, 255, 0.3);
        }
        
        /* Divider styling */
        .auth-divider {
            text-align: center;
            margin: 1.5rem 0;
            position: relative;
        }
        
        .auth-divider::before {
            content: "";
            position: absolute;
            top: 50%;
            left: 0;
            right: 0;
            height: 1px;
            background: linear-gradient(90deg, transparent, #6c63ff20, #8b5cf620, #6c63ff20, transparent);
        }
        
        .auth-divider span {
            background: white;
            padding: 0 1rem;
            position: relative;
            color: #6c63ff;
            font-size: 0.75rem;
            font-weight: 500;
        }
        
        /* Success/Error message styling */
        .stAlert {
            border-radius: 12px;
            border-left: 4px solid;
        }
        
        .stAlert [data-baseweb="notification"] {
            border-radius: 12px;
        }
        
        /* Expander/divider styling */
        hr {
            margin: 1rem 0;
            border-color: #e5e7eb;
        }
        
        /* Label styling */
        .stMarkdown p {
            margin-bottom: 0.25rem;
        }
        
        /* Column gap fix */
        .stColumns {
            gap: 1rem;
        }
        </style>
    """, unsafe_allow_html=True)

    # Main container with card
    st.markdown('<div class="auth-container">', unsafe_allow_html=True)
    st.markdown('<div class="auth-card">', unsafe_allow_html=True)

    # Header with logo and gradient title
    st.markdown("""
        <div class="auth-header">
            <div class="auth-icon">🔗</div>
            <h1 class="auth-title">VendorBridge</h1>
            <p class="auth-subtitle">Procurement & Vendor Management Platform</p>
        </div>
    """, unsafe_allow_html=True)

    # Tabs for Login and Sign Up
    tab_login, tab_signup = st.tabs(["🔐 Login", "📝 Create Account"])

    # ==================== LOGIN TAB ====================
    with tab_login:
        st.markdown('<p style="margin-bottom: 0.75rem; font-weight: 500;">Welcome back</p>', unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Email", placeholder="you@example.com", key="login_email")
            password = st.text_input("Password", type="password", placeholder="••••••••", key="login_password")

            submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                if not email or not password:
                    st.error("❌ Please fill in all fields.")
                else:
                    user = login(email, password)
                    if user:
                        st.session_state.user = user
                        log_activity(user["id"], "Login", "Auth", f"User {user['email']} logged in")
                        st.success("✅ Logged in successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid email or password.")

    # ==================== SIGNUP TAB ====================
    with tab_signup:
        st.markdown('<p style="margin-bottom: 0.75rem; font-weight: 500;">Get started</p>', unsafe_allow_html=True)

        role = st.selectbox(
            "Account type",
            options=["vendor", "procurement_officer", "manager", "admin"],
            format_func=lambda r: {
                "vendor": "🛒 Vendor",
                "procurement_officer": "📋 Procurement Officer",
                "manager": "✓ Manager",
                "admin": "⚙️ Admin",
            }[r],
            key="signup_role"
        )

        with st.form("signup_form", clear_on_submit=False):
            name = st.text_input("Full name", placeholder="John Doe", key="signup_name")
            email = st.text_input("Email", placeholder="you@example.com", key="signup_email")
            password = st.text_input("Password", type="password", placeholder="Create a password", key="signup_password")
            confirm = st.text_input("Confirm password", type="password", placeholder="Confirm your password", key="signup_confirm")

            # Extra vendor fields
            company_name = phone = category = gst = address = ""
            if role == "vendor":
                st.markdown("---")
                st.markdown("**🏢 Business Details**")
                col1, col2 = st.columns(2)
                with col1:
                    company_name = st.text_input("Company name", placeholder="Acme Inc.", key="vendor_company")
                    category = st.selectbox(
                        "Category",
                        ["IT & Software", "Hardware", "Office Supplies", "Logistics", "Consulting", "Manufacturing", "Other"],
                        key="vendor_category"
                    )
                with col2:
                    phone = st.text_input("Phone number", placeholder="+1 234 567 8900", key="vendor_phone")
                    gst = st.text_input("GST number", placeholder="22AAAAA0000A1Z", key="vendor_gst")
                address = st.text_area("Business address", placeholder="Street, City, Postal Code", key="vendor_address")

            submitted = st.form_submit_button("Create Account", use_container_width=True)

            if submitted:
                errors = []
                if not name:
                    errors.append("Name is required.")
                if not email:
                    errors.append("Email is required.")
                if not password:
                    errors.append("Password is required.")
                if password != confirm:
                    errors.append("Passwords do not match.")
                if role == "vendor" and not company_name:
                    errors.append("Company name is required for vendors.")
                if role == "vendor" and not phone:
                    errors.append("Phone number is required for vendors.")

                if errors:
                    for e in errors:
                        st.error(f"❌ {e}")
                else:
                    ok, msg = signup_user(name, email, password, role)
                    if ok:
                        if role == "vendor":
                            new_user = login(email, password)
                            if new_user:
                                ok2, msg2 = signup_vendor(
                                    new_user["id"], company_name, phone, category, gst, address
                                )
                                if not ok2:
                                    st.warning(f"⚠️ Account created but vendor profile failed: {msg2}")
                                else:
                                    st.session_state.user = new_user
                                    log_activity(
                                        new_user["id"], "Login", "Auth",
                                        f"Vendor {new_user['email']} registered and logged in"
                                    )
                                    st.success("✅ Vendor account created! Taking you to your dashboard...")
                                    st.rerun()
                                    return
                        st.success(f"✅ {msg} Please log in.")
                    else:
                        st.error(f"❌ {msg}")

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)