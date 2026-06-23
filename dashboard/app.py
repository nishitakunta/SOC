import streamlit as st
import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from auth import AuthManager

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="SOC Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# --------------------------------------------------
# LOGIN SCREEN
# --------------------------------------------------

if not AuthManager.is_logged_in():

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

        .demo-cred {
            text-align: center;
            margin-top: 20px;
            padding: 12px;
            background: #f1f5f9;
            border-radius: 6px;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="login-container">', unsafe_allow_html=True)

    st.markdown("""
    <div class="login-title">
        <h1>Login ID</h1>
        <p>Security Operations Center</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("login_form"):

        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if submitted:

            if AuthManager.login(
                username,
                password
            ):
                st.success(
                    "✅ Login successful!"
                )
                st.rerun()

            else:
                st.error(
                    "❌ Invalid username or password"
                )



    st.markdown("</div>", unsafe_allow_html=True)

    st.stop()

# --------------------------------------------------
# IMPORTS AFTER LOGIN
# --------------------------------------------------

from streamlit_autorefresh import st_autorefresh
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import logging

# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --------------------------------------------------
# AUTO REFRESH
# --------------------------------------------------

st_autorefresh(
    interval=10000,
    key="dashboard_refresh"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.header {
    background: linear-gradient(
        135deg,
        #1e293b 0%,
        #0f172a 100%
    );
    padding: 25px;
    border-radius: 12px;
    margin-bottom: 20px;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        f"### 👤 {AuthManager.get_current_user()}"
    )

    st.markdown(
        f"**Role:** {st.session_state.user_role}"
    )

    st.divider()

    if st.button(" Logout"):
         AuthManager.logout()
         st.switch_page("app.py")
         st.stop()

    st.divider()

    st.subheader("⚙️ Control Panel")

    if st.button(
        "🔄 Reset All",
        use_container_width=True
    ):

        try:

            conn = sqlite3.connect(
                "database/security.db"
            )

            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM incidents"
            )

            cursor.execute(
                "DELETE FROM blocked_ips"
            )

            conn.commit()
            conn.close()

            if os.path.exists(
                "logs/nginx_access.log"
            ):
                open(
                    "logs/nginx_access.log",
                    "w"
                ).close()

            st.success(
                "✅ System reset complete!"
            )

            st.rerun()

        except Exception as e:
            st.error(str(e))

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="header">
<h1>🛡️ Security Operations Center</h1>
<p>Real-Time Threat Monitoring & Automated Response</p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

try:

    if not os.path.exists(
        "database/security.db"
    ):
        st.error(
            "Database not found."
        )
        st.stop()

    conn = sqlite3.connect(
        "database/security.db"
    )

    df = pd.read_sql(
        """
        SELECT *
        FROM incidents
        ORDER BY updated_at DESC
        """,
        conn
    )

    conn.close()

    if df.empty:

        st.info(
            "⏳ Waiting for incidents..."
        )

        st.stop()

    # ----------------------------------------------
    # LATEST THREAT
    # ----------------------------------------------

    latest = df.iloc[0]

    st.error(
        f"Latest Threat: "
        f"{latest['threat']} "
        f"from {latest['ip']} "
        f"({latest['priority']})"
    )

    # ----------------------------------------------
    # KPI CARDS
    # ----------------------------------------------

    c1, c2, c3, c4 = st.columns(4)
    
    with c1:
        st.metric(
            "🔴 Critical",
            len(
                df[
                    df["priority"] == "Critical"
                ]
            )
        )

    with c2:
        st.metric(
            "🟠 High",
            len(
                df[
                    df["priority"] == "High"
                ]
            )
        )

    with c3:
        st.metric(
            "🟡 Medium",
            len(
                df[
                    df["priority"] == "Medium"
                ]
            )
        )

    with c4:
        st.metric(
            "🟢 Low",
            len(
                df[
                    df["priority"] == "Low"
                ]
            )
        )
    avg_risk = round(
    df["risk_score"].mean(),
    2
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

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.metric(
        "📊 Avg Risk",
        avg_risk
    )

    with m2:
        st.metric(
        "📂 Open",
        open_incidents
    )

    with m3:
        st.metric(
        "🔍 Investigating",
        investigating
    )

    with m4:
        st.metric(
        "✅ Resolved",
        resolved
    )
    st.divider()

    # ----------------------------------------------
    # THREAT LANDSCAPE
    # ----------------------------------------------

    st.subheader(
        "🎯 Threat Landscape"
    )

    left, right = st.columns(2)

    with left:

        threat_counts = (
            df["threat"]
            .value_counts()
            .reset_index()
        )

        threat_counts.columns = [
            "Threat",
            "Count"
        ]

        fig = px.bar(
            threat_counts,
            x="Threat",
            y="Count",
            title="Attack Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.pie(
            df,
            names="threat",
            title="Threat Types"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # ----------------------------------------------
    # PRIORITY / ACTION SUMMARY
    # ----------------------------------------------

    left, right = st.columns(2)

    with left:

        st.subheader(
            "📊 Threat Priorities"
        )

        st.bar_chart(
            df["priority"].value_counts()
        )

    with right:

        st.subheader(
            "⚡ Automated Actions"
        )

        st.bar_chart(
            df["action"].value_counts()
        )

    st.divider()

    # ----------------------------------------------
    # INVESTIGATION VIEW
    # ----------------------------------------------

    st.subheader(
        "⚠️ Incident Investigation"
    )

    investigation_df = df[
        [
            "ip",
            "threat",
            "risk_score",
            "priority",
            "action",
            "status",
            "updated_at"
        ]
    ]

    st.dataframe(
        investigation_df,
        use_container_width=True,
        height=400
    )

    st.divider()

    # ----------------------------------------------
    # LIVE FEED
    # ----------------------------------------------

    st.subheader(
        "🚨 Live Incident Feed"
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    logger.info(
        f"Dashboard loaded {len(df)} incidents"
    )

except Exception as e:

    logger.error(str(e))

    st.error(
        f"Error loading dashboard: {e}"
    )