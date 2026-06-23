import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from auth import AuthManager

# Must be first - set page config before anything else
st.set_page_config(
    page_title="SOC Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# Check if user is logged in
if not AuthManager.is_logged_in():
    # Show login form directly in the main app
    st.markdown("""
    <style>
        .login-container {
            max-width: 400px;
            margin: 80px auto 0;
            padding: 40px;
            border-radius: 12px;
            background: white;
            box-shadow: 0 8px 24px rgba(0,0,0,0.12);
        }
        .login-title {
            text-align: center;
            margin-bottom: 30px;
        }
        .login-title h1 {
            color: #1e293b;
            font-size: 32px;
            margin-bottom: 5px;
        }
        .login-title p {
            color: #64748b;
            font-size: 14px;
        }
        .demo-cred {
            text-align: center;
            margin-top: 20px;
            padding: 12px;
            background: #f1f5f9;
            border-radius: 6px;
            color: #475569;
            font-size: 13px;
        }
        .demo-cred code {
            background: #e2e8f0;
            padding: 2px 8px;
            border-radius: 4px;
            font-weight: 600;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    st.markdown("""
    <div class="login-title">
        <h1>🛡️SOC</h1>
        <p>Security Operations Center</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("🔓 Login", use_container_width=True)
        
        if submitted:
            if AuthManager.login(username, password):
                st.success("✅ Login successful!")
                st.rerun()
            else:
                st.error("❌ Invalid username or password")
    
    st.markdown("""
    <div class="demo-cred">
        <strong>Demo Credentials</strong><br>
        Username: <code>admin</code> &nbsp;|&nbsp; Password: <code>admin</code>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# If we get here, user is logged in - show the dashboard
from streamlit_autorefresh import st_autorefresh
import sqlite3
import pandas as pd
import logging
import plotly.express as px
import plotly.graph_objects as go
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Auto-refresh every 5 seconds
st_autorefresh(interval=5000, key="dashboard_refresh")

# Custom CSS
st.markdown("""
<style>

.stApp{
    background-color:#0B1120;
    color:white;
}

section[data-testid="stSidebar"]{
    background:linear-gradient(
        180deg,
        #111827,
        #0F172A
    );
}

.main-header{
    background:linear-gradient(
        135deg,
        #2563EB,
        #7C3AED
    );
    padding:25px;
    border-radius:20px;
    margin-bottom:20px;
}

.metric-container{
    background:rgba(255,255,255,0.05);
    border:1px solid rgba(255,255,255,0.08);
    border-radius:18px;
    padding:15px;
}

.alert-card{
    background:rgba(239,68,68,.08);
    border-left:4px solid #ef4444;
    padding:15px;
    border-radius:10px;
    margin-bottom:10px;
}

</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown(f"### 👤 {AuthManager.get_current_user()}")
    st.markdown(f"**Role:** {st.session_state.user_role}")
    st.divider()
    
    if st.button("🚪 Logout", use_container_width=True):
        AuthManager.logout()
        st.rerun()
    
    st.divider()
    st.subheader("⚙️ Control Panel")
    
    if st.button("🔄 Reset All", use_container_width=True):
        try:
            conn = sqlite3.connect("database/security.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM incidents")
            cursor.execute("DELETE FROM blocked_ips")
            conn.commit()
            conn.close()
            
            if os.path.exists("logs/nginx_access.log"):
                open("logs/nginx_access.log", "w").close()
            
            st.success("✅ System reset complete!")
            st.rerun()
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    st.divider()
    st.info("💡 System runs continuously. Data persists until reset.")

# Header
st.markdown("""
<div class="main-header">
<h1>🛡️SOC Enterprise</h1>
<p>
Real-Time Threat Detection | Automated Response |
Threat Intelligence Platform
</p>
</div>
""", unsafe_allow_html=True)

# Load data
try:
    if not os.path.exists("database/security.db"):
        st.error("Database not found. Please run init_db.py")
        st.stop()
    
    conn = sqlite3.connect("database/security.db")
    df = pd.read_sql("SELECT * FROM incidents ORDER BY updated_at DESC", conn)
    conn.close()
    
    if df.empty:
        st.info("⏳ Waiting for incidents... The pipeline is collecting data.")
        st.stop()
    
    # Metrics
    critical = len(df[df.priority=="Critical"])
    high = len(df[df.priority=="High"])
    medium = len(df[df.priority=="Medium"])
    low = len(df[df.priority=="Low"])

    c1,c2,c3,c4 = st.columns(4)

    c1.metric(
        "🔴 Critical",
        critical
    )

    c2.metric(
         "🟠 High",
         high
    )

    c3.metric(
    "🟡 Medium",
    medium
    )

    c4.metric(
      "🟢 Low",
      low
    )
    
    st.divider()
    
    # Charts
    left, right = st.columns(2)
    with left:

        fig = px.pie(
        df,
        names="priority",
        hole=.65,
        title="Threat Severity Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    with right:

        action_counts = (
    df["action"]
    .value_counts()
    .reset_index(name="count")
)

    fig = px.bar(
        action_counts,
        x="action",
        y="count",
        title="Automated Response Actions"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    st.divider()
    
    # Top risky IPs
    st.subheader("⚠️ Top 20 Risky IPs")
    top_ips = df.sort_values("risk_score", ascending=False).head(20)
    if not top_ips.empty:
        st.dataframe(top_ips, use_container_width=True)
    
    st.divider()
    st.subheader("📋 Live Incident Feed")
    st.dataframe(df, use_container_width=True)
    
    logger.info(f"Dashboard loaded {len(df)} incidents")
    st.subheader("📋 Incident Investigation Table")

    st.dataframe(
    df,
    use_container_width=True,
    height=500
)
except Exception as e:
    st.error(f"Error loading data: {str(e)}")
    logger.error(f"Dashboard error: {str(e)}")