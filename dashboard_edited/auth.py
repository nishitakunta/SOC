import streamlit as st

class AuthManager:
    @staticmethod
    def is_logged_in():
        return st.session_state.get("logged_in", False)
    
    @staticmethod
    def get_current_user():
        return st.session_state.get("username", "Guest")
    
    @staticmethod
    def login(username, password):
        if username == "admin" and password == "admin":
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.user_role = "Admin"
            return True
        return False
    
    @staticmethod
    def logout():
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.session_state.clear()