import streamlit as st
import hashlib

USERS = {
    "admin": {
        "password": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": "Admin"
    },
    "analyst": {
        "password": hashlib.sha256("analyst123".encode()).hexdigest(),
        "role": "Analyst"
    }
}

class AuthManager:

    @staticmethod
    def is_logged_in():
        return st.session_state.get("logged_in", False)

    @staticmethod
    def get_current_user():
        return st.session_state.get("username", "Guest")

    @staticmethod
    def get_role():
        return st.session_state.get("user_role", "Guest")

    @staticmethod
    def login(username, password):

        hashed = hashlib.sha256(
            password.encode()
        ).hexdigest()

        user = USERS.get(username)

        if user and user["password"] == hashed:

            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.user_role = user["role"]

            return True

        return False

    @staticmethod
    def logout():

        for key in list(st.session_state.keys()):
            del st.session_state[key]