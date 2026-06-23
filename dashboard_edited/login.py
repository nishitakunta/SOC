import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from auth import AuthManager

# Must be first
st.set_page_config(
    page_title="Login - AI-SOC",
    page_icon="🔐",
    layout="centered"
)

# If already logged in, use st.rerun with query param
if AuthManager.is_logged_in():
    st.query_params["page"] = "dashboard"
    st.rerun()
    st.stop()

# Custom CSS
st.markdown("""
<style>
    .login-box {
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

st.markdown('<div class="login-box">', unsafe_allow_html=True)
st.markdown("""
<div class="login-title">
    <h1>🛡️ AI-SOC</h1>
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
            # Use JavaScript redirect as fallback
            st.markdown("""
                <meta http-equiv="refresh" content="0; url=/app" />
                <script>window.location.href = '/app';</script>
            """, unsafe_allow_html=True)
            st.stop()
        else:
            st.error("❌ Invalid username or password")

st.markdown("""
<div class="demo-cred">
    <strong>Demo Credentials</strong><br>
    Username: <code>admin</code> &nbsp;|&nbsp; Password: <code>admin</code>
</div>
""", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)