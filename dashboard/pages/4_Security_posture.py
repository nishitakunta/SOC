import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import sqlite3
import pandas as pd
from auth import AuthManager

# Change this line:
if not AuthManager.is_logged_in():
    st.switch_page("app.py")
    st.stop()

st.set_page_config(page_title="Security Posture", layout="wide")
st.title("🛡️ Security Posture Assessment")

# Rest of your code...
with st.sidebar:
    st.markdown(f"👤 **{AuthManager.get_current_user()}**")
    if st.button("🚪 Logout"):
        AuthManager.logout()
        st.switch_page("app.py")
        st.stop()

try:
    conn = sqlite3.connect("database/security.db")
    df = pd.read_sql("SELECT * FROM incidents", conn)
    conn.close()
    
    if df.empty:
        st.info("No incidents yet.")
        st.stop()
    
    # Compute score
    avg_risk = df["risk_score"].mean()

    score = round(
    max(
        0,
        min(
            100,
            100 - avg_risk
        )
    )
    )
    critical = len(df[df["priority"] == "Critical"])
    high = len(df[df["priority"] == "High"])
    medium = len(df[df["priority"] == "Medium"])
    low = len(df[df["priority"] == "Low"])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🎯 Security Score", f"{score}/100")
    with col2:
        level = "✅ Low Risk" if score >= 80 else "⚠️ Medium Risk" if score >= 60 else "🔴 High Risk"
        st.metric("Risk Level", level)
    with col3:
        st.metric("Active Threats", len(df))
    
    st.divider()
    st.subheader("📊 Threat Breakdown")
    cols = st.columns(4)
    cols[0].metric("🔴 Critical", critical)
    cols[1].metric("🟠 High", high)
    cols[2].metric("🟡 Medium", medium)
    cols[3].metric("🟢 Low", low)
    
    st.divider()
    st.subheader("💡 Recommendations")
    if critical > 0:
        st.error(f"🔴 CRITICAL: {critical} critical incidents require immediate attention")
    if high > 5:
        st.warning(f"🟠 WARNING: {high} high-priority incidents detected")
    if len(df[df["action"] == "BLOCK"]) > len(df) * 0.7:
        st.info("✅ Good: Majority of threats are being blocked")
    
except Exception as e:
    st.error(f"Error: {str(e)}")