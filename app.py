import streamlit as st

import database as db
import auth
from config import APP_NAME, APP_TAGLINE

from pages import (
    home, dashboard, profile, learning, resume_builder, ats_checker,
    coding_test, career, jobs, ai_mentor, notifications, progress,
    reports, settings,
)

st.set_page_config(page_title=APP_NAME, page_icon="🚀", layout="wide", initial_sidebar_state="expanded")

db.init_db()
auth.init_session()


def render_sidebar_header():
    with st.sidebar:
        st.markdown(f"### 🚀 {APP_NAME}")
        st.caption(APP_TAGLINE)
        st.divider()

        user = auth.current_user()
        if user:
            st.success(f"Logged in as **{user['name']}**\n\n_{user['role']}_")
            unread = len(db.get_notifications(user["id"], unread_only=True))
            if unread:
                st.caption(f"🔔 {unread} new notification(s)")
            if st.button("Log Out", width='stretch'):
                auth.logout()
                st.rerun()
        else:
            st.info("Not logged in — open **Home** or any tool page to sign up.")


def render_sidebar_footer():
    with st.sidebar:
        st.divider()
        st.caption("Demo build — AI scoring runs locally using rule-based heuristics "
                    "as a stand-in for the spaCy / scikit-learn pipeline in the project spec.")


def run_native_navigation():
    """Preferred path: Streamlit >= 1.36 with st.navigation / st.Page."""
    pages = {
        "Explore": [
            st.Page(home.render, title="Home", icon="🏠", default=True, url_path="home"),
        ],
        "My Career": [
            st.Page(profile.render, title="My Profile", icon="👤", url_path="profile"),
            st.Page(dashboard.render, title="Dashboard", icon="📊", url_path="dashboard"),
            st.Page(career.render, title="Career", icon="🧭", url_path="career"),
            st.Page(learning.render, title="Learning", icon="📚", url_path="learning"),
        ],
        "Tools": [
            st.Page(resume_builder.render, title="Resume Builder", icon="📝", url_path="resume-builder"),
            st.Page(ats_checker.render, title="ATS Checker", icon="✅", url_path="ats-checker"),
            st.Page(coding_test.render, title="Coding Test", icon="💻", url_path="coding-test"),
            st.Page(jobs.render, title="Jobs", icon="💼", url_path="jobs"),
            st.Page(ai_mentor.render, title="AI Mentor", icon="🤖", url_path="ai-mentor"),
        ],
        "Account": [
            st.Page(progress.render, title="Progress", icon="📈", url_path="progress"),
            st.Page(reports.render, title="Reports", icon="📄", url_path="reports"),
            st.Page(notifications.render, title="Notifications", icon="🔔", url_path="notifications"),
            st.Page(settings.render, title="Settings", icon="⚙️", url_path="settings"),
        ],
    }
    render_sidebar_header()
    pg = st.navigation(pages)
    render_sidebar_footer()
    pg.run()


def run_fallback_navigation():
    """Fallback for Streamlit < 1.36 (no st.navigation support)."""
    nav_items = [
        ("Home", "🏠", home), ("My Profile", "👤", profile), ("Dashboard", "📊", dashboard),
        ("Career", "🧭", career), ("Learning", "📚", learning),
        ("Resume Builder", "📝", resume_builder), ("ATS Checker", "✅", ats_checker),
        ("Coding Test", "💻", coding_test), ("Jobs", "💼", jobs), ("AI Mentor", "🤖", ai_mentor),
        ("Progress", "📈", progress), ("Reports", "📄", reports),
        ("Notifications", "🔔", notifications), ("Settings", "⚙️", settings),
    ]
    render_sidebar_header()
    with st.sidebar:
        labels = [f"{icon}  {name}" for name, icon, _ in nav_items]
        keys = [name for name, _, _ in nav_items]
        current = st.session_state.get("nav", "Home")
        index = keys.index(current) if current in keys else 0
        choice = st.radio("Navigate", labels, index=index, label_visibility="collapsed")
        st.session_state["nav"] = keys[labels.index(choice)]
    render_sidebar_footer()

    nav = st.session_state.get("nav", "Home")
    page_module = dict((n, m) for n, _, m in nav_items).get(nav, home)
    page_module.render()


def main():
    if hasattr(st, "navigation") and hasattr(st, "Page"):
        run_native_navigation()
    else:
        run_fallback_navigation()


if __name__ == "__main__":
    main()
