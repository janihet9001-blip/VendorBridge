import streamlit as st
import pandas as pd
import plotly.graph_objects as go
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

/* KPI cards */
.vb-stat-card {
    background: #ffffff; border-radius: 18px; padding: 1.4rem 1.5rem;
    position: relative; overflow: hidden;
    box-shadow: 0 2px 8px rgba(108,99,255,0.08), 0 1px 3px rgba(0,0,0,0.05);
    border: 1px solid rgba(108,99,255,0.08);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.vb-stat-card:hover { transform: translateY(-3px); box-shadow: 0 12px 32px rgba(108,99,255,0.15); }
.vb-stat-card .stat-accent {
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: var(--accent, linear-gradient(90deg,#6c63ff,#8b5cf6));
    border-radius: 18px 18px 0 0;
}
.vb-stat-card .stat-icon {
    width: 46px; height: 46px; border-radius: 14px;
    background: var(--icon-bg, rgba(108,99,255,0.08));
    display: flex; align-items: center; justify-content: center;
    font-size: 1.35rem; margin-bottom: 1rem;
}
.vb-stat-card .stat-label {
    font-size: 0.70rem; font-weight: 700; color: #9ca3af;
    text-transform: uppercase; letter-spacing: 0.09em; margin-bottom: 0.4rem;
}
.vb-stat-card .stat-value {
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 2rem;
    font-weight: 800; color: #111827; line-height: 1; letter-spacing: -0.03em;
}
.vb-stat-card .stat-sub { font-size: 0.74rem; color: #9ca3af; margin-top: 0.4rem; }

/* Data tables */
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
.vb-table-wrap tbody td { padding: 0.85rem 1.2rem; font-size: 0.83rem; color: #374151; }
.mono { font-family: 'Courier New', monospace; font-size: 0.78rem; color: #6c63ff; font-weight: 600; background: rgba(108,99,255,0.07); padding: 2px 8px; border-radius: 6px; }

.chart-container {
    background: #ffffff; border-radius: 16px; padding: 1.2rem;
    box-shadow: 0 2px 8px rgba(108,99,255,0.07);
    border: 1px solid rgba(108,99,255,0.08);
}
.empty-state {
    background: #fafbff; color: #9ca3af; text-align: center;
    padding: 2rem 1rem; border: 1px dashed #c7d2fe;
    border-radius: 16px; font-size: 0.85rem; margin-bottom: 1rem;
}

/* Streamlit overrides */
.stButton > button {
    background: #ffffff !important; border: 1px solid #e5e7eb !important;
    border-radius: 8px !important; color: #374151 !important;
    font-weight: 500 !important; box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
.stButton > button:hover { border-color: #6c63ff !important; color: #6c63ff !important; }
button[kind="primary"] {
    background: linear-gradient(135deg, #6c63ff, #8b5cf6) !important;
    border: none !important; border-radius: 8px !important; color: #ffffff !important;
    font-weight: 600 !important; box-shadow: 0 4px 15px rgba(108,99,255,0.35) !important;
}
div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 0.83rem !important; }
.stPlotlyChart { border-radius: 16px; overflow: hidden; }
hr { border-color: #f3f4f6 !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem !important; }
</style>
"""

def stat_card(label, value, icon, accent, icon_bg, sub=""):
    return f"""
    <div class="vb-stat-card" style="--accent:{accent};--icon-bg:{icon_bg};">
        <div class="stat-accent"></div>
        <div class="stat-icon">{icon}</div>
        <div class="stat-label">{label}</div>
        <div class="stat-value">{value}</div>
        {"<div class='stat-sub'>" + sub + "</div>" if sub else ""}
    </div>"""

def chart_layout(fig, height=300):
    fig.update_layout(
        paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family="Inter", color="#9ca3af", size=11),
        margin=dict(l=10, r=10, t=30, b=10), height=height,
        xaxis=dict(gridcolor="rgba(108,99,255,0.07)", linecolor="rgba(108,99,255,0.12)", tickfont=dict(color="#9ca3af")),
        yaxis=dict(gridcolor="rgba(108,99,255,0.07)", linecolor="rgba(108,99,255,0.12)", tickfont=dict(color="#9ca3af")),
        legend=dict(bgcolor="rgba(255,255,255,0.95)", bordercolor="#e5e7eb", font=dict(color="#374151")),
    )
    return fig


def show(user):
    st.markdown(VENDORBRIDGE_CSS, unsafe_allow_html=True)
    st.markdown("""
    <div class="page-header">
        <div class="page-header-title">Reports</div>
        <div class="page-header-sub">Procurement analytics, spend trends, and exportable data</div>
    </div>
    """, unsafe_allow_html=True)

    conn = get_conn()

    # ── KPI row ───────────────────────────────────────────────────────────────
    total_spend  = conn.execute("SELECT COALESCE(SUM(grand_total),0) FROM purchase_orders WHERE status != 'cancelled'").fetchone()[0]
    total_pos    = conn.execute("SELECT COUNT(*) FROM purchase_orders").fetchone()[0]
    total_rfqs   = conn.execute("SELECT COUNT(*) FROM rfqs").fetchone()[0]
    win_rate_row = conn.execute("SELECT COUNT(*) FROM quotations WHERE status='approved'").fetchone()[0]
    total_q      = conn.execute("SELECT COUNT(*) FROM quotations").fetchone()[0]
    win_rate     = f"{(win_rate_row/total_q*100):.0f}%" if total_q else "—"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(stat_card("Total Spend", f"₹{total_spend:,.0f}", "💰",
            "linear-gradient(90deg,#6c63ff,#8b5cf6)", "rgba(108,99,255,0.08)", "Across all POs"), unsafe_allow_html=True)
    with c2:
        st.markdown(stat_card("Purchase Orders", total_pos, "📦",
            "linear-gradient(90deg,#10b981,#06b6d4)", "rgba(16,185,129,0.08)", "Total issued"), unsafe_allow_html=True)
    with c3:
        st.markdown(stat_card("Total RFQs", total_rfqs, "📋",
            "linear-gradient(90deg,#f59e0b,#f97316)", "rgba(245,158,11,0.08)", "All time"), unsafe_allow_html=True)
    with c4:
        st.markdown(stat_card("Approval Rate", win_rate, "✅",
            "linear-gradient(90deg,#8b5cf6,#ec4899)", "rgba(139,92,246,0.08)", "Quotations approved"), unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    st.markdown("<div style='margin-top:1.2rem'></div>", unsafe_allow_html=True)
    left, right = st.columns([3, 2])

    with left:
        st.markdown('<div class="vb-section">Monthly Spend Trend</div>', unsafe_allow_html=True)
        spend_rows = conn.execute("""
            SELECT strftime('%b %Y', created_at) AS month,
                   strftime('%Y-%m', created_at) AS sort_key,
                   SUM(grand_total) AS total
            FROM purchase_orders
            WHERE created_at >= date('now','-12 months') AND status != 'cancelled'
            GROUP BY sort_key ORDER BY sort_key
        """).fetchall()
        if spend_rows:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            fig = go.Figure(go.Bar(
                x=[r[0] for r in spend_rows], y=[r[2] for r in spend_rows],
                marker=dict(
                    color=[r[2] for r in spend_rows],
                    colorscale=[[0,"rgba(108,99,255,0.3)"],[0.5,"rgba(108,99,255,0.65)"],[1,"#6c63ff"]],
                    line=dict(width=0),
                ),
                text=[f"₹{r[2]:,.0f}" for r in spend_rows],
                textposition="outside", textfont=dict(size=10, color="#9ca3af"),
            ))
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-state">No spend data yet.</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="vb-section">Quotation Status Breakdown</div>', unsafe_allow_html=True)
        q_rows = conn.execute("SELECT status, COUNT(*) FROM quotations GROUP BY status").fetchall()
        if q_rows:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            labels = [r[0].replace("_"," ").title() for r in q_rows]
            values = [r[1] for r in q_rows]
            fig2 = go.Figure(go.Pie(
                labels=labels, values=values, hole=0.6,
                marker=dict(colors=["#6c63ff","#10b981","#f59e0b","#ef4444","#8b5cf6"][:len(labels)],
                            line=dict(color="#ffffff", width=2)),
                textinfo="label+percent", textfont=dict(size=10, color="#374151"),
            ))
            fig2.update_layout(showlegend=False)
            st.plotly_chart(chart_layout(fig2, 280), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-state">No quotations yet.</div>', unsafe_allow_html=True)

    # ── Vendor Spend Table ────────────────────────────────────────────────────
    st.markdown('<div class="vb-section">Spend by Vendor</div>', unsafe_allow_html=True)
    vendor_spend = conn.execute("""
        SELECT v.company_name, COUNT(po.id) AS po_count,
               SUM(po.grand_total) AS total_spend,
               MAX(po.created_at) AS last_po
        FROM purchase_orders po
        JOIN vendors v ON v.id = po.vendor_id
        WHERE po.status != 'cancelled'
        GROUP BY v.id ORDER BY total_spend DESC
    """).fetchall()

    if vendor_spend:
        rows_html = "".join(f"""
        <tr>
            <td style="font-weight:600;color:#111827">{r[0]}</td>
            <td><span class="mono">{r[1]}</span></td>
            <td style="font-weight:700;color:#10b981">&#8377;{r[2]:,.2f}</td>
            <td style="color:#9ca3af;font-size:.76rem">{str(r[3])[:10]}</td>
        </tr>""" for r in vendor_spend)
        st.markdown(f"""
        <div class="vb-table-wrap"><table>
            <thead><tr><th>Vendor</th><th>POs</th><th>Total Spend</th><th>Last PO</th></tr></thead>
            <tbody>{rows_html}</tbody>
        </table></div>""", unsafe_allow_html=True)

        df_vendor = pd.DataFrame(vendor_spend, columns=["Vendor","PO Count","Total Spend","Last PO"])
        st.download_button("Download Vendor Spend CSV", df_vendor.to_csv(index=False),
                           file_name=f"vendor_spend_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")
    else:
        st.markdown('<div class="empty-state">No spend data yet.</div>', unsafe_allow_html=True)

    # ── RFQ Activity Table ────────────────────────────────────────────────────
    st.markdown('<div class="vb-section">RFQ Activity</div>', unsafe_allow_html=True)
    rfq_rows = conn.execute("""
        SELECT r.title, r.status, r.quantity, r.deadline,
               COUNT(q.id) AS quote_count, u.name AS created_by
        FROM rfqs r
        LEFT JOIN quotations q ON q.rfq_id = r.id
        LEFT JOIN users u ON u.id = r.created_by
        GROUP BY r.id ORDER BY r.created_at DESC
    """).fetchall()

    STATUS_COLOR = {"open": "#10b981", "closed": "#ef4444", "cancelled": "#f59e0b"}

    if rfq_rows:
        rows_html = "".join(f"""
        <tr>
            <td style="font-weight:600;color:#111827">{r[0]}</td>
            <td><span style="font-size:0.72rem;font-weight:700;color:{STATUS_COLOR.get(r[1],'#9ca3af')}">{r[1].upper()}</span></td>
            <td>{r[2]}</td>
            <td style="color:#9ca3af;font-size:.76rem">{r[3] or '—'}</td>
            <td><span class="mono">{r[4]}</span></td>
            <td style="color:#9ca3af;font-size:.76rem">{r[5] or '—'}</td>
        </tr>""" for r in rfq_rows)
        st.markdown(f"""
        <div class="vb-table-wrap"><table>
            <thead><tr><th>RFQ Title</th><th>Status</th><th>Qty</th><th>Deadline</th><th>Quotes</th><th>Created By</th></tr></thead>
            <tbody>{rows_html}</tbody>
        </table></div>""", unsafe_allow_html=True)

        df_rfq = pd.DataFrame(rfq_rows, columns=["Title","Status","Quantity","Deadline","Quote Count","Created By"])
        st.download_button("Download RFQ Report CSV", df_rfq.to_csv(index=False),
                           file_name=f"rfq_report_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")
    else:
        st.markdown('<div class="empty-state">No RFQ data yet.</div>', unsafe_allow_html=True)

    conn.close()
    log_activity(user["id"], "Viewed Reports", "Reports", "")