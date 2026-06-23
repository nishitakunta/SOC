import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import sqlite3
from auth import AuthManager
# Change this line:
if not AuthManager.is_logged_in():
    st.switch_page("app.py")
    st.stop()

st.set_page_config(page_title="Incident Response", layout="wide")
st.title("⚡ Incident Response Center")

# Rest of your code...

with st.sidebar:
    st.markdown(f"👤 **{AuthManager.get_current_user()}**")
    if st.button("🚪 Logout"):
        AuthManager.logout()
        st.switch_page("app.py")
        st.stop()

try:
    conn = sqlite3.connect("database/security.db")
    cursor = conn.cursor()
    rows = cursor.execute("SELECT id, ip, status, priority, risk_score, action FROM incidents ORDER BY risk_score DESC").fetchall()
    
    if not rows:
        st.info("✅ No incidents to respond to")
        conn.close()
        st.stop()
    
    st.subheader(f"📋 Total Incidents: {len(rows)}")
    status_filter = st.selectbox("Filter by Status", ["All", "OPEN", "INVESTIGATING", "RESOLVED"])
    filtered = rows if status_filter == "All" else [r for r in rows if r[2] == status_filter]
    
    for row in filtered:
        id, ip, status, priority, risk, action = row
        cols = st.columns([3, 1, 1])
        with cols[0]:
            st.markdown(f"**Incident #{id}** – IP: `{ip}` | Priority: `{priority}` | Risk: {risk} | Status: `{status}`")
        with cols[1]:
            if st.button("✅ Resolve", key=f"resolve_{id}"):
                cursor.execute("UPDATE incidents SET status='RESOLVED' WHERE id=?", (id,))
                conn.commit()
                st.success(f"Resolved incident {id}")
                st.rerun()
        with cols[2]:
            if st.button("🔍 Investigate", key=f"invest_{id}"):
                cursor.execute("UPDATE incidents SET status='INVESTIGATING' WHERE id=?", (id,))
                conn.commit()
                st.info(f"Investigating incident {id}")
                st.rerun()
        st.divider()
    
    conn.close()
    
except Exception as e:
    st.error(f"Error: {str(e)}")