import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import sqlite3
import pandas as pd
from auth import AuthManager

# Change this line:
if not AuthManager.is_logged_in():
    st.switch_page("app.py")  # Not "dashboard/login.py"
    st.stop()

st.set_page_config(page_title="Execution Summary", layout="wide")
st.title("📊 Executive Security Summary")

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
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📋 Total Incidents", len(df))
    with col2:
        st.metric("🔴 Critical", len(df[df["priority"] == "Critical"]))
    with col3:
        st.metric("🚫 Blocked", len(df[df["action"] == "BLOCK"]))
    with col4:
        st.metric("🟠 High Risk", len(df[df["priority"] == "High"]))
    
    st.divider()
    st.subheader("🎯 Risk Distribution")
    col1, col2 = st.columns(2)
    with col1:
        st.bar_chart(df["priority"].value_counts())
    with col2:
        st.bar_chart(df["action"].value_counts())
    
except Exception as e:
    st.error(f"Error: {str(e)}")