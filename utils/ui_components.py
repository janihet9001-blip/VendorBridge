# utils/ui_components.py
import streamlit as st
from pathlib import Path

def load_css():
    """Load centralized CSS"""
    css_file = Path(__file__).parent.parent / "styles" / "theme.css"
    if css_file.exists():
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def page_header(title: str, subtitle: str = ""):
    """Render page header with consistent styling"""
    load_css()
    st.markdown(f"""
        <div class="page-container">
            <div class="page-header">
                <h1 class="page-title">{title}</h1>
                {f'<p class="page-subtitle">{subtitle}</p>' if subtitle else ''}
            </div>
        </div>
    """, unsafe_allow_html=True)
    return '<div class="page-container">' not in st.session_state

def stat_card(label: str, value, icon: str = "", color: str = "blue"):
    """Render a statistics card"""
    colors = {
        "blue": "linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)",
        "green": "linear-gradient(135deg, #065f46 0%, #10b981 100%)",
        "amber": "linear-gradient(135deg, #92400e 0%, #f59e0b 100%)",
        "red": "linear-gradient(135deg, #991b1b 0%, #ef4444 100%)",
        "purple": "linear-gradient(135deg, #5b21b6 0%, #8b5cf6 100%)"
    }
    gradient = colors.get(color, colors["blue"])
    
    st.markdown(f"""
        <div class="stat-card" style="--gradient-blue:{gradient}">
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
            {f'<div class="stat-icon">{icon}</div>' if icon else ''}
        </div>
    """, unsafe_allow_html=True)

def badge(status: str, type: str = "info"):
    """Render a status badge"""
    badge_classes = {
        "success": "badge-success",
        "warning": "badge-warning", 
        "danger": "badge-danger",
        "info": "badge-info"
    }
    badge_class = badge_classes.get(type, "badge-info")
    return f'<span class="badge {badge_class}">{status}</span>'

def card(title: str, content=None, actions=None):
    """Render a card component"""
    with st.container():
        st.markdown(f"""
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">{title}</h3>
                </div>
                <div class="card-body">
        """, unsafe_allow_html=True)
        if content:
            content()
        st.markdown("</div></div>", unsafe_allow_html=True)

def progress_tracker(steps: list, current_step: int):
    """Render a progress tracker"""
    html = '<div class="progress-tracker">'
    for i, step in enumerate(steps):
        status = "completed" if i < current_step else "active" if i == current_step else ""
        html += f"""
            <div class="progress-step {status}">
                <div class="progress-marker">
                    { "✓" if i < current_step else str(i + 1) }
                </div>
                <div class="progress-label">{step}</div>
            </div>
        """
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

def metric_row(metrics: list):
    """Render a row of metrics"""
    cols = st.columns(len(metrics))
    for col, metric in zip(cols, metrics):
        with col:
            stat_card(metric["label"], metric["value"], metric.get("icon", ""), metric.get("color", "blue"))

def confirm_dialog(message: str, key: str):
    """Create a confirmation dialog"""
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Confirm", key=f"confirm_{key}"):
            return True
    with col2:
        if st.button("❌ Cancel", key=f"cancel_{key}"):
            return False
    return None