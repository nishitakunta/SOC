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

import streamlit as st
import sqlite3
import pandas as pd

from auth import AuthManager

# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

if not AuthManager.is_logged_in():
    st.switch_page("app.py")
    st.stop()

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Execution Summary",
    layout="wide",
    page_icon="📊"
)

st.title("📊 Executive Security Summary")

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        f"👤 **{AuthManager.get_current_user()}**"
    )

    if st.button("🚪 Logout"):
        AuthManager.logout()
        st.switch_page("app.py")
        st.stop()

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

try:

    conn = sqlite3.connect(
        "database/security.db"
    )

    df = pd.read_sql(
        "SELECT * FROM incidents",
        conn
    )

    conn.close()

    if df.empty:
        st.info(
            "No incidents available yet."
        )
        st.stop()

    # --------------------------------------------------
    # KPI CALCULATIONS
    # --------------------------------------------------

    total_incidents = len(df)

    critical = len(
        df[df["priority"] == "Critical"]
    )

    high = len(
        df[df["priority"] == "High"]
    )

    medium = len(
        df[df["priority"] == "Medium"]
    )

    low = len(
        df[df["priority"] == "Low"]
    )

    blocked = len(
        df[df["action"] == "BLOCK"]
    )

    resolved = len(
        df[df["status"] == "RESOLVED"]
    )

    investigating = len(
        df[df["status"] == "INVESTIGATING"]
    )

    open_incidents = len(
        df[df["status"] == "OPEN"]
    )

    avg_risk = round(
        df["risk_score"].mean(),
        2
    )

    security_score = round(
        max(
            0,
            min(
                100,
                100 - avg_risk
            )
        )
    )

    # --------------------------------------------------
    # TOP KPI CARDS
    # --------------------------------------------------

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        st.metric(
            "📋 Total Incidents",
            total_incidents
        )

    with c2:
        st.metric(
            "🔴 Critical",
            critical
        )

    with c3:
        st.metric(
            "🟠 High",
            high
        )

    with c4:
        st.metric(
            "🚫 Blocked",
            blocked
        )

    with c5:
        st.metric(
            "📊 Avg Risk",
            avg_risk
        )

    st.divider()

    # --------------------------------------------------
    # INCIDENT STATUS
    # --------------------------------------------------

    s1, s2, s3 = st.columns(3)

    with s1:
        st.metric(
            "📂 Open",
            open_incidents
        )

    with s2:
        st.metric(
            "🔍 Investigating",
            investigating
        )

    with s3:
        st.metric(
            "✅ Resolved",
            resolved
        )

    st.divider()

    # --------------------------------------------------
    # SECURITY SCORE
    # --------------------------------------------------

    st.subheader(
        "🛡️ Security Posture"
    )

    if security_score >= 80:

        st.success(
            f"Security Score: {security_score}/100"
        )

    elif security_score >= 60:

        st.warning(
            f"Security Score: {security_score}/100"
        )

    else:

        st.error(
            f"Security Score: {security_score}/100"
        )

    st.divider()

    # --------------------------------------------------
    # CHARTS
    # --------------------------------------------------

    st.subheader(
        "📈 Security Analytics"
    )

    left, right = st.columns(2)

    with left:

        st.markdown(
            "#### Threat Priority Distribution"
        )

        st.bar_chart(
            df["priority"].value_counts()
        )

    with right:

        st.markdown(
            "#### Automated Response Actions"
        )

        st.bar_chart(
            df["action"].value_counts()
        )

    st.divider()

    # --------------------------------------------------
    # STATUS OVERVIEW
    # --------------------------------------------------

    st.subheader(
        "📌 Incident Status Overview"
    )

    st.bar_chart(
        df["status"].value_counts()
    )

    st.divider()

    # --------------------------------------------------
    # RECENT INCIDENTS
    # --------------------------------------------------

    st.subheader(
        "🚨 Recent Incidents"
    )

    st.dataframe(
        df[
            [
                "ip",
                "threat",
                "risk_score",
                "priority",
                "action",
                "status",
                "updated_at"
            ]
        ].sort_values(
            by="risk_score",
            ascending=False
        ),
        use_container_width=True,
        height=400
    )

except Exception as e:

    st.error(
        f"Error loading execution summary: {str(e)}"
    )