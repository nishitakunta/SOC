import streamlit as st
import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )
    )
)

from auth import AuthManager

# Authentication check
if not AuthManager.is_logged_in():
    st.switch_page("app.py")
    st.stop()

import sqlite3
import json
import logging
from auth import AuthManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Authentication
if not AuthManager.is_logged_in():
    st.query_params["page"] = "login"
    st.rerun()
    st.stop()

st.set_page_config(
    page_title="Blocked IPs",
    layout="wide",
    page_icon="🚫"
)

st.title("🚫 Blocked IP Management")

with st.sidebar:
    st.markdown(
        f"👤 **{AuthManager.get_current_user()}**"
    )

    if st.button("🚪 Logout"):
        AuthManager.logout()
        st.switch_page("app.py")
        st.stop()

try:

    db_path = "database/security.db"

    if not os.path.exists(db_path):
        st.error("Database not found")
        st.stop()

    conn = sqlite3.connect(db_path)

    rows = conn.execute("""
        SELECT
            i.ip,
            i.priority,
            i.risk_score,
            i.action,
            b.added_at
        FROM incidents i
        INNER JOIN blocked_ips b
            ON i.ip = b.ip
        ORDER BY i.risk_score DESC
    """).fetchall()

    conn.close()

    if not rows:
        st.info("✅ No blocked IPs currently")
        st.stop()

    st.subheader(
        f"📊 Total Blocked IPs: {len(rows)}"
    )
    critical_blocked = sum(
    1 for row in rows
    if row[1] == "Critical"
)

    high_blocked = sum(
    1 for row in rows
    if row[1] == "High"
)

    avg_risk = round(
    sum(row[2] for row in rows)
    / len(rows),
    2
)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
        "🚫 Blocked IPs",
        len(rows)
    )

    with c2:
        st.metric(
        "🔴 Critical Blocked",
        critical_blocked
    )

    with c3:
        st.metric(
        "📊 Avg Risk",
        avg_risk
    )

    data = []

    for row in rows:
        data.append({
            "IP Address": row[0],
            "Priority": row[1],
            "Risk Score": row[2],
            "Action": row[3],
            "Blocked Since": row[4]
        })

    st.dataframe(
        data,
        use_container_width=True
    )

    st.divider()

    st.subheader("📥 Export Blocked IPs")

    blocked_json = {
        row[0]: True
        for row in rows
    }

    st.download_button(
        label="Download JSON",
        data=json.dumps(
            blocked_json,
            indent=4
        ),
        file_name="blocked_ips.json",
        mime="application/json"
    )

    logger.info(
        f"Displayed {len(rows)} blocked IPs"
    )

except Exception as e:

    logger.error(str(e))

    st.error(
        f"Error loading blocked IPs: {str(e)}"
    )