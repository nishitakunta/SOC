import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from auth import AuthManager


# Auth check FIRST
if not AuthManager.is_logged_in():
    st.switch_page("app.py")  # Now this will work because app.py is the main script
    st.stop()

st.set_page_config(page_title="IP Control", layout="wide", page_icon="🎮")

import requests
import sqlite3
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Custom CSS
st.markdown("""
<style>
    .header-card {
        background: linear-gradient(135deg, #a855f7 0%, #7e22ce 100%);
        color: white;
        padding: 20px;
        border-radius: 8px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar with logout
with st.sidebar:
    st.markdown(f"👤 **{AuthManager.get_current_user()}** ({st.session_state.user_role.upper()})")
    if st.button("🚪 Logout"):
        AuthManager.logout()
        st.switch_page("app.py")
        st.stop()

st.markdown('<div class="header-card"><h1>🎮 IP Control Center</h1><p>Manually block or unblock IP addresses</p></div>', unsafe_allow_html=True)

API_BASE = "http://127.0.0.1:8000"

try:
    conn = sqlite3.connect("database/security.db")
    df = pd.read_sql("SELECT id, ip, priority, risk_score, action, status FROM incidents ORDER BY risk_score DESC", conn)
    conn.close()
    
    if df.empty:
        st.info("✅ No incidents to manage")
        st.stop()
    
    st.subheader(f"🎯 Manage {len(df)} Incidents")
    col1, col2, col3 = st.columns(3)
    with col1:
        p_filter = st.selectbox("Priority", ["All", "Critical", "High", "Medium", "Low"])
    with col2:
        a_filter = st.selectbox("Action", ["All", "BLOCK", "RATE_LIMIT", "MONITOR"])
    with col3:
        s_filter = st.selectbox("Status", ["All", "OPEN", "RESOLVED", "INVESTIGATING"])
    
    filtered = df.copy()
    if p_filter != "All":
        filtered = filtered[filtered["priority"] == p_filter]
    if a_filter != "All":
        filtered = filtered[filtered["action"] == a_filter]
    if s_filter != "All":
        filtered = filtered[filtered["status"] == s_filter]
    
    st.markdown("---")
    if filtered.empty:
        st.info("No incidents match filters")
        st.stop()
    
    st.write(f"Showing {len(filtered)} of {len(df)} incidents")
    
    for _, row in filtered.iterrows():
        cols = st.columns([2, 1, 1, 1])
        with cols[0]:
            st.markdown(f"**{row['ip']}** | Priority: `{row['priority']}` | Risk: {row['risk_score']} | Status: `{row['status']}`")
        with cols[1]:
            if st.button("🚫 Block", key=f"block_{row['id']}"):
                try:
                    r = requests.post(f"{API_BASE}/block/{row['ip']}", timeout=5)
                    if r.status_code == 200:
                        st.success(f"✅ {row['ip']} blocked")
                        st.rerun()
                    else:
                        st.error(f"Error: {r.text}")
                except Exception as e:
                    st.error(f"API error: {str(e)}")
        with cols[2]:
            if st.button("🔓 Unblock", key=f"unblock_{row['id']}"):
                try:
                    r = requests.post(f"{API_BASE}/unblock/{row['ip']}", timeout=5)
                    if r.status_code == 200:
                        st.success(f"✅ {row['ip']} unblocked")
                        st.rerun()
                    else:
                        st.error(f"Error: {r.text}")
                except Exception as e:
                    st.error(f"API error: {str(e)}")
        with cols[3]:
            if st.button("ℹ️ Info", key=f"info_{row['id']}"):
                with st.expander(f"Details for {row['ip']}"):
                    st.json(dict(row))
        st.markdown("---")
    
    logger.info(f"IP control page displayed {len(filtered)} records")
    
except Exception as e:
    st.error(f"Error: {str(e)}")
    logger.error(f"IP control error: {str(e)}")