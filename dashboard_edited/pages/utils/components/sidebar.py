import streamlit as st
from auth import AuthManager

def render_sidebar():

    with st.sidebar:

        st.image(
            "assets/logo.png",
            width=120
        )

        st.markdown(
            f"### {AuthManager.get_current_user()}"
        )

        st.divider()

        if st.button("Logout"):
            AuthManager.logout()
            st.rerun()