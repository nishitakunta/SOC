import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import logging
from auth import AuthManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Authentication
if not AuthManager.is_logged_in():
    st.switch_page("app.py")
    st.stop()

st.set_page_config(
    page_title="Threat Summary",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Threat Summary Dashboard")

try:
    conn = sqlite3.connect("database/security.db")

    incidents = pd.read_sql("""
        SELECT *
        FROM incidents
        ORDER BY updated_at DESC
    """, conn)

    blocked = pd.read_sql("""
        SELECT *
        FROM blocked_ips
    """, conn)

    conn.close()

    if incidents.empty:
        st.warning("No incidents available yet.")
        st.stop()

    # ==========================
    # KPI METRICS
    # ==========================

    total_incidents = len(incidents)

    critical = len(
        incidents[
            incidents["priority"] == "Critical"
        ]
    )

    high = len(
        incidents[
            incidents["priority"] == "High"
        ]
    )

    blocked_count = len(blocked)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "🚨 Total Incidents",
        total_incidents
    )

    c2.metric(
        "🔴 Critical",
        critical
    )

    c3.metric(
        "🟠 High",
        high
    )

    c4.metric(
        "🚫 Blocked IPs",
        blocked_count
    )

    st.divider()

    # ==========================
    # PRIORITY BREAKDOWN
    # ==========================

    col1, col2 = st.columns(2)

    with col1:

        priority_counts = (
            incidents["priority"]
            .value_counts()
            .reset_index()
        )

        priority_counts.columns = [
            "Priority",
            "Count"
        ]

        fig = px.pie(
            priority_counts,
            names="Priority",
            values="Count",
            title="Threat Severity Distribution",
            hole=0.5
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        action_counts = (
            incidents["action"]
            .value_counts()
            .reset_index()
        )

        action_counts.columns = [
            "Action",
            "Count"
        ]

        fig = px.bar(
            action_counts,
            x="Action",
            y="Count",
            title="Automated Response Actions"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # ==========================
    # TOP RISKY IPS
    # ==========================

    st.subheader("⚠️ Top 10 High Risk IPs")

    top_ips = (
        incidents
        .sort_values(
            by="risk_score",
            ascending=False
        )
        .head(10)
    )

    st.dataframe(
        top_ips[
            [
                "ip",
                "risk_score",
                "priority",
                "action",
                "status"
            ]
        ],
        use_container_width=True
    )

    st.divider()

    # ==========================
    # INCIDENT STATUS
    # ==========================

    st.subheader("📈 Incident Status")

    status_counts = (
        incidents["status"]
        .value_counts()
        .reset_index()
    )

    status_counts.columns = [
        "Status",
        "Count"
    ]

    fig = px.bar(
        status_counts,
        x="Status",
        y="Count",
        title="Incident Status Overview"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # ==========================
    # RECENT INCIDENTS
    # ==========================

    st.subheader("📋 Recent Incidents")

    st.dataframe(
        incidents.head(25),
        use_container_width=True,
        height=500
    )

except Exception as e:
    logger.error(str(e))
    st.error(f"Error loading threat summary: {str(e)}")