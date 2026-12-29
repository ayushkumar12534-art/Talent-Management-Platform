import streamlit as st
import database as db
from config import ROLES


def init_session():
    defaults = {"user": None, "nav": "Home"}
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def is_logged_in():
    return st.session_state.get("user") is not None


def current_user():
    return st.session_state.get("user")


def logout():
    st.session_state["user"] = None
    st.session_state["nav"] = "Home"


def login_signup_widget():
    """Renders login/signup tabs in the sidebar. Returns nothing; updates session_state."""
    tab_login, tab_signup = st.tabs(["Login", "Sign Up"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_pw")
            submitted = st.form_submit_button("Log In", width='stretch', type="primary")
        if submitted:
            user = db.authenticate_user(email.strip().lower(), password)
            if user:
                st.session_state["user"] = user
                st.success(f"Welcome back, {user['name']}!")
                st.rerun()
            else:
                st.error("Invalid email or password.")

    with tab_signup:
        with st.form("signup_form"):
            name = st.text_input("Full Name")
            email2 = st.text_input("Email", key="signup_email")
            password2 = st.text_input("Password", type="password", key="signup_pw")
            role = st.selectbox("I am a...", ROLES)
            submitted2 = st.form_submit_button("Create Account", width='stretch', type="primary")
        if submitted2:
            if not (name and email2 and password2):
                st.error("Please fill in all fields.")
            else:
                ok, msg = db.create_user(name.strip(), email2.strip().lower(), password2, role)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)


def require_login():
    """Call at the top of a protected page. Shows the auth widget and stops if not logged in."""
    if not is_logged_in():
        st.info("Please log in or create a free account to continue.")
        login_signup_widget()
        st.stop()
