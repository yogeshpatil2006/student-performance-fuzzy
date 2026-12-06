"""
================================================================================
Student Performance Evaluation System Using Fuzzy Logic
MSc Computer Science - Computational Intelligence (CI) Project
Upgraded with SQLite Database Integration (Python sqlite3)
================================================================================
Run command:
  streamlit run app.py --server.port 8501
================================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import time
from datetime import datetime, date
from pathlib import Path
import fuzzy_system
import database

# ------------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & DATABASE INITIALIZATION
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="Student Performance Evaluation System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize SQLite database schema automatically on application startup
database.init_db()

# ------------------------------------------------------------------------------
# 2. SESSION STATE INITIALIZATION
# ------------------------------------------------------------------------------
if 'theme' not in st.session_state:
    st.session_state['theme'] = 'light'
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = "Student"
if 'attendance' not in st.session_state:
    st.session_state['attendance'] = 75
if 'internal' not in st.session_state:
    st.session_state['internal'] = 68
if 'assignment' not in st.session_state:
    st.session_state['assignment'] = 72
if 'study_hours' not in st.session_state:
    st.session_state['study_hours'] = 5
if 'has_evaluated' not in st.session_state:
    st.session_state['has_evaluated'] = False
if 'animate_score' not in st.session_state:
    st.session_state['animate_score'] = False
if 'last_eval_result' not in st.session_state:
    st.session_state['last_eval_result'] = None
if 'last_saved_eval_id' not in st.session_state:
    st.session_state['last_saved_eval_id'] = None
if 'selected_student_id' not in st.session_state:
    st.session_state['selected_student_id'] = "STU101"
if 'evaluation_history' not in st.session_state:
    st.session_state['evaluation_history'] = []

is_dark = (st.session_state['theme'] == 'dark')

# ------------------------------------------------------------------------------
# 3. DYNAMIC THEME CSS VARIABLES
# ------------------------------------------------------------------------------
if is_dark:
    theme_vars = """
        --bg-app: #0b0f19;
        --bg-surface: #111827;
        --card-bg: #151d2e;
        --card-hover-bg: #1a253a;
        --card-border: #1e2d4a;
        --card-border-hover: #3b82f6;
        --card-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.4);
        --card-shadow-hover: 0 16px 32px -4px rgba(37, 99, 235, 0.28);
        --text-primary: #f8fafc;
        --text-secondary: #cbd5e1;
        --text-muted: #64748b;
        --accent-blue: #3b82f6;
        --accent-blue-hover: #60a5fa;
        --header-bg: #131b2e;
        --hero-gradient: linear-gradient(135deg, #0b1329 0%, #1e3a8a 50%, #1d4ed8 100%);
        --input-card-bg: #151d2e;
        --input-badge-bg: #1e293b;
        --input-badge-text: #94a3b8;
        --input-badge-border: #334155;
        --toggle-bg: #151d2e;
        --flow-step-bg: #151d2e;
        --flow-step-border: #1e2d4a;
        --flow-arrow: #475569;
        --rec-highlight-bg: #1a243b;
        --rec-highlight-border: #3b82f6;
        --diag-item-hover: #1e293b;
        --diag-border: #1e2d4a;
        --expander-bg: #151d2e;
        --expander-border: #1e2d4a;
        --footer-color: #64748b;
        --footer-border: #1e2d4a;
        --progress-track: #1e293b;
        --progress-border: #334155;
        --btn-secondary-bg: #151d2e;
        --btn-secondary-border: #1e2d4a;
        --btn-secondary-text: #cbd5e1;
        --btn-secondary-hover-bg: #1a253a;
        --btn-secondary-hover-border: #3b82f6;
        --btn-secondary-hover-text: #38bdf8;
        --stat-bg: #131b2e;
        --stat-border: #1e2d4a;
        --tab-bg: #111827;
        --tab-border: #1e2d4a;
    """
else:
    theme_vars = """
        --bg-app: #f8fafc;
        --bg-surface: #f1f5f9;
        --card-bg: #ffffff;
        --card-hover-bg: #ffffff;
        --card-border: #e2e8f0;
        --card-border-hover: #93c5fd;
        --card-shadow: 0 4px 16px -2px rgba(0, 0, 0, 0.04);
        --card-shadow-hover: 0 16px 32px -4px rgba(37, 99, 235, 0.12);
        --text-primary: #0f172a;
        --text-secondary: #475569;
        --text-muted: #94a3b8;
        --accent-blue: #2563eb;
        --accent-blue-hover: #1d4ed8;
        --header-bg: #ffffff;
        --hero-gradient: linear-gradient(135deg, #1e3a8a 0%, #2563eb 60%, #3b82f6 100%);
        --input-card-bg: #ffffff;
        --input-badge-bg: #f1f5f9;
        --input-badge-text: #475569;
        --input-badge-border: #e2e8f0;
        --toggle-bg: #f1f5f9;
        --flow-step-bg: #ffffff;
        --flow-step-border: #e2e8f0;
        --flow-arrow: #94a3b8;
        --rec-highlight-bg: #f8fafc;
        --rec-highlight-border: #2563eb;
        --diag-item-hover: #f8fafc;
        --diag-border: #f1f5f9;
        --expander-bg: #ffffff;
        --expander-border: #e2e8f0;
        --footer-color: #94a3b8;
        --footer-border: #e2e8f0;
        --progress-track: #f1f5f9;
        --progress-border: #e2e8f0;
        --btn-secondary-bg: #ffffff;
        --btn-secondary-border: #e2e8f0;
        --btn-secondary-text: #334155;
        --btn-secondary-hover-bg: #eff6ff;
        --btn-secondary-hover-border: #2563eb;
        --btn-secondary-hover-text: #2563eb;
        --stat-bg: #ffffff;
        --stat-border: #e2e8f0;
        --tab-bg: #ffffff;
        --tab-border: #e2e8f0;
    """

# ------------------------------------------------------------------------------
# 4. GLOBAL CSS STYLING & ANIMATIONS
# ------------------------------------------------------------------------------
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    :root {{
        {theme_vars}
    }}

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    /* Full Page Background Transition */
    .stApp {{
        background-color: var(--bg-app) !important;
        color: var(--text-primary) !important;
        transition: background-color 0.35s cubic-bezier(0.25, 0.8, 0.25, 1), 
                    color 0.35s cubic-bezier(0.25, 0.8, 0.25, 1);
    }}

    .stApp p, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5 {{
        color: var(--text-primary) !important;
        transition: color 0.35s ease;
    }}
    .stApp small, .stApp .stCaption {{
        color: var(--text-muted) !important;
    }}

    /* Keyframe Animations */
    @keyframes heroSlideDown {{
        0% {{ opacity: 0; transform: translateY(-16px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
    }}

    @keyframes cardFadeSlideUp {{
        0% {{ opacity: 0; transform: translateY(18px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
    }}

    @keyframes resultCardReveal {{
        0% {{ opacity: 0; transform: scale(0.96) translateY(12px); }}
        100% {{ opacity: 1; transform: scale(1) translateY(0); }}
    }}

    @keyframes badgePop {{
        0% {{ opacity: 0; transform: scale(0.82); }}
        70% {{ transform: scale(1.05); }}
        100% {{ opacity: 1; transform: scale(1); }}
    }}

    /* Header Bar */
    .header-title-text {{
        font-size: 1.35rem;
        font-weight: 800;
        color: var(--text-primary) !important;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }}
    .header-subtitle-text {{
        font-size: 0.88rem;
        font-weight: 500;
        color: var(--text-muted);
    }}
    .user-chip {{
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: var(--input-badge-bg);
        color: var(--text-primary);
        padding: 0.35rem 0.85rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        border: 1px solid var(--card-border);
    }}

    /* Tabs Styling */
    div[data-baseweb="tab-list"] {{
        gap: 0.4rem !important;
        background-color: var(--toggle-bg) !important;
        padding: 0.35rem 0.5rem !important;
        border-radius: 14px !important;
        border: 1px solid var(--card-border) !important;
        margin-bottom: 1.2rem !important;
    }}
    div[data-baseweb="tab"] {{
        border-radius: 10px !important;
        padding: 0.45rem 1rem !important;
        font-weight: 600 !important;
        font-size: 0.92rem !important;
        color: var(--text-secondary) !important;
        border: none !important;
        background: transparent !important;
        transition: all 0.22s ease !important;
    }}
    div[data-baseweb="tab"][aria-selected="true"] {{
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35) !important;
    }}

    /* Login Card */
    .login-container-card {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 22px;
        padding: 2.5rem 2.2rem;
        box-shadow: var(--card-shadow);
        animation: cardFadeSlideUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        max-width: 480px;
        margin: 2rem auto;
        text-align: center;
    }}
    .login-badge-info {{
        background: var(--input-badge-bg);
        border: 1px solid var(--input-badge-border);
        color: var(--text-secondary);
        padding: 0.5rem 1rem;
        border-radius: 10px;
        font-size: 0.84rem;
        margin: 1rem 0;
        text-align: left;
    }}

    /* Cards */
    .content-card {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1.2rem;
        box-shadow: var(--card-shadow);
        animation: cardFadeSlideUp 0.45s ease-out;
        transition: background-color 0.35s ease, border-color 0.35s ease;
    }}

    .stat-metric-card {{
        background: var(--stat-bg);
        border: 1px solid var(--stat-border);
        border-radius: 14px;
        padding: 1.1rem 1rem;
        text-align: center;
        box-shadow: var(--card-shadow);
        transition: transform 0.25s ease, border-color 0.25s ease;
    }}
    .stat-metric-card:hover {{
        transform: translateY(-2px);
        border-color: var(--accent-blue);
    }}
    .stat-val {{
        font-size: 1.85rem;
        font-weight: 800;
        color: var(--accent-blue);
        line-height: 1.15;
    }}
    .stat-lbl {{
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-top: 0.2rem;
    }}

    /* Theme Toggle Radio */
    div[data-testid="stRadio"] > div {{
        background: var(--toggle-bg) !important;
        padding: 3px 6px !important;
        border-radius: 999px !important;
        border: 1px solid var(--card-border) !important;
        display: flex !important;
        justify-content: center !important;
        gap: 6px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04) !important;
        transition: all 0.3s ease !important;
    }}
    div[data-testid="stRadio"] label {{
        padding: 2px 10px !important;
        border-radius: 999px !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        cursor: pointer !important;
        color: var(--text-secondary) !important;
        transition: all 0.25s ease !important;
    }}

    /* Input Cards */
    .input-card-container {{
        background: var(--input-card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 1.2rem 1.4rem 0.9rem 1.4rem;
        box-shadow: var(--card-shadow);
        transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
        margin-bottom: 0.9rem;
    }}
    .input-card-container:hover {{
        transform: translateY(-3px);
        box-shadow: var(--card-shadow-hover);
        border-color: var(--card-border-hover);
    }}
    .input-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.3rem;
    }}
    .input-label {{
        font-size: 1.05rem;
        font-weight: 700;
        color: var(--text-primary) !important;
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }}
    .input-unit-badge {{
        font-size: 0.78rem;
        font-weight: 600;
        background-color: var(--input-badge-bg);
        color: var(--input-badge-text);
        padding: 0.2rem 0.6rem;
        border-radius: 8px;
        border: 1px solid var(--input-badge-border);
    }}
    .input-caption {{
        font-size: 0.82rem;
        color: var(--text-muted);
        margin-bottom: 0.2rem;
    }}

    .placeholder-card {{
        background: var(--card-bg);
        border: 2px dashed var(--card-border);
        border-radius: 20px;
        padding: 2.8rem 1.8rem;
        text-align: center;
        color: var(--text-muted);
        margin: 1.2rem 0;
        animation: cardFadeSlideUp 0.5s ease-out;
    }}



    /* Buttons */
    div.stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 0.85rem 2.2rem !important;
        font-size: 1.12rem !important;
        font-weight: 700 !important;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.35) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        cursor: pointer !important;
    }}
    div.stButton > button[kind="primary"]:hover {{
        transform: translateY(-2px) scale(1.01) !important;
        box-shadow: 0 10px 28px rgba(37, 99, 235, 0.5) !important;
    }}

    div.stButton > button:not([kind="primary"]) {{
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        border: 1px solid var(--btn-secondary-border) !important;
        background-color: var(--btn-secondary-bg) !important;
        color: var(--btn-secondary-text) !important;
        transition: all 0.2s ease !important;
    }}
    div.stButton > button:not([kind="primary"]):hover {{
        border-color: var(--btn-secondary-hover-border) !important;
        color: var(--btn-secondary-hover-text) !important;
        background-color: var(--btn-secondary-hover-bg) !important;
        transform: translateY(-2px) !important;
    }}

    /* Expanders */
    details {{
        border-radius: 16px !important;
        border: 1px solid var(--expander-border) !important;
        background-color: var(--expander-bg) !important;
        box-shadow: var(--card-shadow) !important;
        margin-bottom: 0.8rem !important;
    }}
    summary {{
        font-weight: 600 !important;
        color: var(--text-primary) !important;
        padding: 0.8rem 1.1rem !important;
    }}

    /* Footer */
    .project-footer {{
        text-align: center;
        color: var(--footer-color);
        font-size: 0.88rem;
        font-weight: 500;
        padding: 2rem 0 1rem 0;
        border-top: 1px solid var(--footer-border);
        margin-top: 2.5rem;
    }}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# 5. DEMO LOGIN SCREEN (IF NOT LOGGED IN)
# ------------------------------------------------------------------------------
if not st.session_state['logged_in']:
    login_top_left, login_top_right = st.columns([4.5, 1.5])
    with login_top_right:
        theme_choice_login = st.radio(
            "Theme Toggle Login",
            options=["☀ Light", "🌙 Dark"],
            index=1 if is_dark else 0,
            horizontal=True,
            label_visibility="collapsed",
            key="login_theme_radio"
        )
        new_theme_l = 'dark' if "Dark" in theme_choice_login else 'light'
        if new_theme_l != st.session_state['theme']:
            st.session_state['theme'] = new_theme_l
            st.rerun()

    col_space1, col_card, col_space2 = st.columns([1, 1.4, 1])
    with col_card:
        st.markdown(r"""
        <div class="login-container-card">
            <div style="font-size: 2.8rem; margin-bottom: 0.4rem;">🎓</div>
            <div style="font-size: 1.55rem; font-weight: 800; color: var(--text-primary); margin-bottom: 0.25rem;">
                Student Performance Evaluation System
            </div>
            <div style="font-size: 0.95rem; font-weight: 500; color: var(--text-muted); margin-bottom: 1.2rem;">
                Fuzzy Logic Based Academic Evaluation with SQLite Storage
            </div>
            <div class="login-badge-info">
                🔑 <b>Demo Login Credentials:</b><br>
                • <b>Username:</b> <code>student</code><br>
                • <b>Password:</b> <code>student123</code>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            username_input = st.text_input("Username", value="student", placeholder="Enter username")
            password_input = st.text_input("Password", value="student123", type="password", placeholder="Enter password")
            submit_login = st.form_submit_button("🔐 Login to Dashboard", use_container_width=True)

            if submit_login:
                if username_input.strip() == "student" and password_input.strip() == "student123":
                    st.session_state['logged_in'] = True
                    st.session_state['username'] = "Student"
                    st.session_state['has_evaluated'] = False
                    st.session_state['last_eval_result'] = None
                    st.session_state['attendance'] = 75
                    st.session_state['internal'] = 68
                    st.session_state['assignment'] = 72
                    st.session_state['study_hours'] = 5
                    st.success("Login successful! Loading dashboard...")
                    time.sleep(0.2)
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password. Please use demo credentials: student / student123")

    st.markdown(r"""
    <div class="project-footer">
        Student Performance Evaluation System | Computational Intelligence Project (SQLite Integrated)
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ==============================================================================
# 6. MAIN APPLICATION DASHBOARD (LOGGED-IN VIEW)
# ==============================================================================

# ------------------------------------------------------------------------------
# 6.0 STATE MANAGEMENT CALLBACKS (RUN BEFORE WIDGET RENDERING)
# ------------------------------------------------------------------------------
def handle_logout():
    st.session_state['logged_in'] = False
    st.session_state['has_evaluated'] = False
    st.session_state['last_eval_result'] = None

def apply_preset(att, intern, asgn, std):
    st.session_state['attendance'] = att
    st.session_state['internal'] = intern
    st.session_state['assignment'] = asgn
    st.session_state['study_hours'] = std
    st.session_state['has_evaluated'] = False
    st.session_state['last_eval_result'] = None
    st.session_state['animate_score'] = False

def reset_evaluation_state():
    st.session_state['has_evaluated'] = False
    st.session_state['animate_score'] = False
    st.session_state['last_eval_result'] = None
    st.session_state['last_saved_eval_id'] = None
    st.session_state['attendance'] = 75
    st.session_state['internal'] = 68
    st.session_state['assignment'] = 72
    st.session_state['study_hours'] = 5


# ------------------------------------------------------------------------------
# 6.1 POLISHED TOP HEADER BAR
# ------------------------------------------------------------------------------
head_col1, head_col2 = st.columns([3.8, 2.2])

with head_col1:
    st.markdown(r"""
    <div style="padding: 0.4rem 0;">
        <div class="header-title-text">🎓 Student Performance Evaluation System</div>
        <div class="header-subtitle-text">Fuzzy Logic Based Academic Evaluation with SQLite Storage</div>
    </div>
    """, unsafe_allow_html=True)

with head_col2:
    sub_col1, sub_col2, sub_col3 = st.columns([1.5, 1.1, 1.4])
    with sub_col1:
        st.markdown(
            f'<div style="padding-top: 0.35rem;"><span class="user-chip">👤 {st.session_state["username"]}</span></div>',
            unsafe_allow_html=True
        )
    with sub_col2:
        st.button("🚪 Logout", key="btn_logout", on_click=handle_logout, use_container_width=True)
    with sub_col3:
        theme_choice = st.radio(
            "Theme Toggle Main",
            options=["☀ Light", "🌙 Dark"],
            index=1 if is_dark else 0,
            horizontal=True,
            label_visibility="collapsed",
            key="main_theme_radio"
        )
        new_theme = 'dark' if "Dark" in theme_choice else 'light'
        if new_theme != st.session_state['theme']:
            st.session_state['theme'] = new_theme
            st.rerun()

st.markdown("<div style='margin-bottom: 0.4rem;'></div>", unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# 6.2 MAIN NAVIGATION TABS
# ------------------------------------------------------------------------------
tab_eval, tab_students, tab_history, tab_analytics, tab_db = st.tabs([
    "🎯 Evaluate Performance",
    "👥 Student Records",
    "📋 Evaluation History",
    "📊 Analytics Dashboard",
    "⚙️ Database & Viva Tools"
])


# ==============================================================================
# TAB 1: 🎯 EVALUATE PERFORMANCE
# ==============================================================================
with tab_eval:
    # 1. Student Selection Row
    all_students = database.get_all_students()
    if not all_students:
        database.init_db()
        all_students = database.get_all_students()

    student_options = {s["student_id"]: f"{s['student_id']} — {s['name']} ({s['class_or_course']})" for s in all_students}
    
    col_sel1, col_sel2 = st.columns([3, 1.2])
    with col_sel1:
        # Determine default index
        s_keys = list(student_options.keys())
        default_idx = 0
        if st.session_state['selected_student_id'] in s_keys:
            default_idx = s_keys.index(st.session_state['selected_student_id'])

        selected_student_key = st.selectbox(
            "Select Student for Evaluation:",
            options=s_keys,
            format_func=lambda k: student_options[k],
            index=default_idx,
            key="eval_student_selector"
        )
        st.session_state['selected_student_id'] = selected_student_key

    with col_sel2:
        st.markdown("<div style='padding-top: 1.85rem;'></div>", unsafe_allow_html=True)
        with st.popover("➕ Quick Add Student"):
            with st.form("quick_add_student_form", clear_on_submit=True):
                q_id = st.text_input("Student ID (e.g., STU102)", placeholder="STU102")
                q_name = st.text_input("Student Name", placeholder="e.g., Ananya Verma")
                q_course = st.text_input("Class / Course", value="MSc Computer Science")
                q_submit = st.form_submit_button("Register Student", use_container_width=True)
                if q_submit:
                    ok_q, msg_q = database.add_student(q_id, q_name, q_course)
                    if ok_q:
                        st.session_state['selected_student_id'] = q_id.strip().upper()
                        st.success(msg_q)
                        time.sleep(0.3)
                        st.rerun()
                    else:
                        st.error(msg_q)

    # 2. Quick Demo Presets
    st.markdown("##### ⚡ Quick Academic Profiles *(for live viva demo)*")
    col_p1, col_p2, col_p3, col_p4 = st.columns(4)
    with col_p1:
        st.button("🌟 High Achiever", key="preset_high", on_click=apply_preset, args=(92, 88, 90, 8), use_container_width=True)
    with col_p2:
        st.button("⚖️ Average Student", key="preset_avg", on_click=apply_preset, args=(62, 58, 60, 4), use_container_width=True)
    with col_p3:
        st.button("⚠️ Low Attendance", key="preset_low_att", on_click=apply_preset, args=(38, 82, 75, 5), use_container_width=True)
    with col_p4:
        st.button("🚨 At-Risk Student", key="preset_risk", on_click=apply_preset, args=(30, 25, 35, 1), use_container_width=True)

    st.markdown("<div style='margin-bottom: 0.6rem;'></div>", unsafe_allow_html=True)

    # 3. 2x2 Academic Input Sliders Grid
    st.markdown("### 📝 Student Academic Parameters")
    col_in1, col_in2 = st.columns(2)

    with col_in1:
        # Card 1: Attendance
        st.markdown(r"""
        <div class="input-card-container">
            <div class="input-header">
                <span class="input-label">📊 Attendance</span>
                <span class="input-unit-badge">0 – 100%</span>
            </div>
            <div class="input-caption">Classroom regularity: Low (0–50%), Medium (35–85%), High (70–100%)</div>
        </div>
        """, unsafe_allow_html=True)
        attendance = st.slider(
            "Attendance Percentage", min_value=0, max_value=100, step=1,
            label_visibility="collapsed", key="attendance"
        )

        # Card 2: Assignment Marks
        st.markdown(r"""
        <div class="input-card-container">
            <div class="input-header">
                <span class="input-label">📚 Assignment Marks</span>
                <span class="input-unit-badge">0 – 100</span>
            </div>
            <div class="input-caption">Continuous coursework & practicals: Low (0–50), Medium (35–85), High (70–100)</div>
        </div>
        """, unsafe_allow_html=True)
        assignment = st.slider(
            "Assignment Marks", min_value=0, max_value=100, step=1,
            label_visibility="collapsed", key="assignment"
        )

    with col_in2:
        # Card 3: Internal Marks
        st.markdown(r"""
        <div class="input-card-container">
            <div class="input-header">
                <span class="input-label">📝 Internal Marks</span>
                <span class="input-unit-badge">0 – 100</span>
            </div>
            <div class="input-caption">Periodic internal tests: Low (0–50), Medium (35–85), High (70–100)</div>
        </div>
        """, unsafe_allow_html=True)
        internal = st.slider(
            "Internal Examination Marks", min_value=0, max_value=100, step=1,
            label_visibility="collapsed", key="internal"
        )

        # Card 4: Study Hours
        st.markdown(r"""
        <div class="input-card-container">
            <div class="input-header">
                <span class="input-label">⏱ Study Hours</span>
                <span class="input-unit-badge">0 – 12 hours/day</span>
            </div>
            <div class="input-caption">Dedicated independent study: Low (0–5 hrs), Medium (3–9 hrs), High (7–12 hrs)</div>
        </div>
        """, unsafe_allow_html=True)
        study_hours = st.slider(
            "Daily Study Hours", min_value=0, max_value=12, step=1,
            label_visibility="collapsed", key="study_hours"
        )

    # 4. Primary Evaluate & Save Button
    st.markdown("<div style='margin-top: 0.4rem;'></div>", unsafe_allow_html=True)
    btn_col1, btn_col2, btn_col3 = st.columns([1, 2, 1])
    with btn_col2:
        evaluate_clicked = st.button("⚡ Evaluate & Save Performance", type="primary", key="btn_evaluate", use_container_width=True)

    if evaluate_clicked:
        st.session_state['has_evaluated'] = True
        st.session_state['animate_score'] = True
        with st.spinner("Computing Mamdani Fuzzy Inference & Saving to SQLite..."):
            time.sleep(0.2)

        # 1. Execute untouched Fuzzy Logic calculations
        eval_result = fuzzy_system.evaluate_student(attendance, internal, assignment, study_hours)
        st.session_state['last_eval_result'] = eval_result

        # 2. Persist to SQLite Database (avoiding duplicate inserts on double click)
        eval_token = f"{st.session_state['selected_student_id']}_{attendance}_{internal}_{assignment}_{study_hours}"
        if st.session_state.get('last_saved_eval_token') != eval_token:
            ok_save, save_msg, inserted_id = database.add_evaluation(
                student_id=st.session_state['selected_student_id'],
                attendance=attendance,
                internal_marks=internal,
                assignment_marks=assignment,
                study_hours=study_hours,
                performance_score=eval_result["score"],
                performance_category=eval_result["category"],
                recommendation=eval_result["overview_recommendation"]
            )
            if ok_save:
                st.session_state['last_saved_eval_id'] = inserted_id
                st.session_state['last_saved_eval_token'] = eval_token
                st.toast(f"✅ Evaluation saved to SQLite database (Record #{inserted_id})", icon="💾")
                if 'evaluation_history' in st.session_state:
                    st.session_state['evaluation_history'].append({
                        "student_id": st.session_state['selected_student_id'],
                        "score": eval_result["score"],
                        "category": eval_result["category"],
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
            else:
                st.error(f"Failed to save evaluation to SQLite: {save_msg}")

    # 5. Results Section
    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)

    if not st.session_state.get('has_evaluated', False) or st.session_state.get('last_eval_result') is None:
        st.markdown(r"""
        <div class="placeholder-card">
            <div style="font-size: 2.2rem; margin-bottom: 0.4rem;">🎯</div>
            <div style="font-size: 1.25rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.35rem;">Ready to evaluate</div>
            <div style="font-size: 0.95rem; max-width: 520px; margin: 0 auto; color: var(--text-muted);">
                Select a registered student, adjust academic parameters above, and click <b>Evaluate & Save Performance</b>.
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        eval_result = st.session_state['last_eval_result']
        score = eval_result["score"]
        category = eval_result["category"]
        overview_rec = eval_result["overview_recommendation"]

        st.markdown("### 📊 Performance Evaluation Result")

        # 1. Performance Score & 2. Performance Category
        col_res1, col_res2 = st.columns(2)
        with col_res1:
            st.metric("Performance Score", f"{score:.1f} / 100")
            st.progress(min(1.0, max(0.0, score / 100.0)))
            st.markdown(f"*Performance Score: {score:.1f}/100 • Defuzzified via Centroid Method (Calculated via Centroid: {score:.2f})*")
        with col_res2:
            st.metric("Performance Category", category)
            if category == "Excellent":
                st.success(f"🌟 **Category:** {category} Performance")
            elif category == "Good":
                st.info(f"⭐ **Category:** {category} Performance")
            elif category == "Average":
                st.warning(f"⚡ **Category:** {category} Performance")
            else:
                st.error(f"⚠️ **Category:** {category} Performance")

        # 3. Attendance, 4. Internal Marks, 5. Assignment Marks, 6. Study Hours
        st.markdown("#### Academic Parameters Evaluated")
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        col_m1.metric("Attendance", f"{attendance}%")
        col_m2.metric("Internal Marks", f"{internal} / 100")
        col_m3.metric("Assignment Marks", f"{assignment} / 100")
        col_m4.metric("Study Hours", f"{study_hours} hrs/day")

        # 7. Short Recommendation
        st.info(f"💡 **Short Recommendation:** {overview_rec}")

        st.markdown("<div style='margin-top: 0.8rem;'></div>", unsafe_allow_html=True)
        r_col1, r_col2, r_col3 = st.columns([1.5, 1, 1.5])
        with r_col2:
            st.button("🔄 New Evaluation / Reset", key="btn_reset_eval", on_click=reset_evaluation_state, use_container_width=True)

    # 6. Simple Fuzzy Logic Process Section
    st.markdown("---")
    st.markdown("### 🔄 Fuzzy Logic Process")

    fcol1, fcol2 = st.columns([1, 1.4])
    with fcol1:
        st.markdown(
            "**Student Inputs**\n\n"
            "↓\n\n"
            "**Fuzzification**\n\n"
            "↓\n\n"
            "**Membership Functions**\n\n"
            "↓\n\n"
            "**Fuzzy IF-THEN Rules**\n\n"
            "↓\n\n"
            "**Mamdani Fuzzy Inference**\n\n"
            "↓\n\n"
            "**Centroid Defuzzification**\n\n"
            "↓\n\n"
            "**Performance Score**\n\n"
            "↓\n\n"
            "**Category & Recommendation**"
        )

    with fcol2:
        st.markdown("#### 📝 Four Student Inputs:")
        st.markdown(
            "- **Attendance**\n"
            "- **Internal Marks**\n"
            "- **Assignment Marks**\n"
            "- **Study Hours**"
        )
        st.info(
            "**Process Explanation:**\n\n"
            "1. **Student Inputs:** Crisp values for Attendance, Internal Marks, Assignment Marks, and Study Hours.\n"
            "2. **Fuzzification:** Translating numerical inputs into linguistic terms (*Low*, *Medium*, *High*).\n"
            "3. **Membership Functions:** Triangular membership functions calculate membership degrees $\\mu \\in [0, 1]$.\n"
            "4. **Fuzzy IF-THEN Rules:** Knowledge base rules evaluate combinations of academic parameters.\n"
            "5. **Mamdani Fuzzy Inference:** Combines active rule strengths using Min-Max implication logic.\n"
            "6. **Centroid Defuzzification:** Converts aggregated fuzzy output back into a crisp performance score.\n"
            "7. **Performance Score:** Final evaluated score out of 100.\n"
            "8. **Category & Recommendation:** Classifies score into Poor, Average, Good, or Excellent with actionable recommendations."
        )

    st.markdown("### 📚 Computational Intelligence & Fuzzy Logic Details")

    with st.expander("📜 2. Fuzzy Rules Applied (Mamdani Knowledge Base)", expanded=False):
        st.write("The system evaluates 23 expert rules to determine academic standing:")
        rule_c1, rule_c2 = st.columns(2)
        with rule_c1:
            st.markdown("**Poor Performance Rules:**")
            st.markdown("""
            - `IF` Attendance is Low `AND` Internal is Low `THEN` Performance is Poor
            - `IF` Internal is Low `AND` Assignment is Low `THEN` Performance is Poor
            - `IF` Internal is Low `AND` Study Hours is Low `THEN` Performance is Poor
            - `IF` Attendance is Low `OR` Internal is Low `THEN` Performance is Poor
            - `IF` Attendance is Low `AND` Assignment is Low `THEN` Performance is Poor
            """)
            st.markdown("**Average Performance Rules:**")
            st.markdown("""
            - `IF` Attendance is Medium `AND` Internal is Medium `THEN` Performance is Average
            - `IF` Internal is Medium `AND` Assignment is Medium `THEN` Performance is Average
            - `IF` Attendance is Low `AND` Internal is High `THEN` Performance is Average
            - `IF` Attendance is High `AND` Internal is Low `THEN` Performance is Average
            - `IF` Internal is Medium `AND` Study Hours is Medium `THEN` Performance is Average
            """)
        with rule_c2:
            st.markdown("**Good Performance Rules:**")
            st.markdown("""
            - `IF` Internal is High `AND` Assignment is Medium `THEN` Performance is Good
            - `IF` Internal is Medium `AND` Assignment is High `THEN` Performance is Good
            - `IF` Attendance is High `AND` Internal is Medium `THEN` Performance is Good
            - `IF` Internal is High `AND` Study Hours is Medium `THEN` Performance is Good
            - `IF` Assignment is High `AND` Study Hours is High `AND` Internal is Medium `THEN` Performance is Good
            """)
            st.markdown("**Excellent Performance Rules:**")
            st.markdown("""
            - `IF` Attendance is High `AND` Internal is High `AND` Assignment is High `THEN` Performance is Excellent
            - `IF` Internal is High `AND` Assignment is High `AND` Study Hours is High `THEN` Performance is Excellent
            - `IF` Attendance is High `AND` Internal is High `AND` Study Hours is High `THEN` Performance is Excellent
            - `IF` Attendance is High `AND` Internal is High `AND` Assignment is High `AND` Study Hours is High `THEN` Performance is Excellent
            """)

    with st.expander("📈 3. Fuzzy Membership Function Visualizations", expanded=False):
        st.caption("Matplotlib subplots showing input membership curves and output centroid marker, automatically matched to your theme.")
        last_eval = st.session_state.get('last_eval_result')
        current_score = last_eval["score"] if (st.session_state.get('has_evaluated') and last_eval) else None
        fig = fuzzy_system.plot_membership_functions(
            attendance_val=attendance, internal_val=internal, assignment_val=assignment,
            study_val=study_hours, defuzz_score=current_score, dark_mode=is_dark
        )
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with st.expander("ℹ️ 4. About Project & Viva Summary", expanded=False):
        st.markdown("""
        - **Project Title:** Student Performance Evaluation System Using Fuzzy Logic
        - **Objective:** Model real-world academic performance appraisal by handling subjective, continuous inputs (Attendance, Exam Marks, Continuous Assessment, Study Hours) through computational intelligence.
        - **Core AI/CI Technique:** Mamdani Fuzzy Inference System (FIS) with Triangular Membership Functions (`trimf`) and Centroid Defuzzification (Center of Gravity).
        - **Database Architecture:** Embedded SQLite (`data/student_performance.db`) with Foreign Key integrity and ACID transactions.
        - **Technology Stack:** Python, Streamlit, Scikit-Fuzzy (`skfuzzy`), SQLite3, NumPy, Pandas, Matplotlib, SciPy.
        - **Why Fuzzy Logic for Viva?** Crisp systems enforce brittle cutoffs (e.g. 74.9% failing a 75% attendance rule). Fuzzy logic enables gradual membership transitions, mirroring human grading fairness.
        """)


# ==============================================================================
# TAB 2: 👥 STUDENT RECORDS (SEARCH, REGISTER, DETAILS, SAFE DELETE)
# ==============================================================================
with tab_students:
    st.markdown("### 👥 Student Directory & Registration")

    s_col_reg, s_col_list = st.columns([1.2, 2.3])

    with s_col_reg:
        st.markdown(r"""
        <div class="content-card">
            <div style="font-size: 1.15rem; font-weight: 700; margin-bottom: 0.3rem;">Register New Student</div>
            <div style="font-size: 0.82rem; color: var(--text-muted); margin-bottom: 1rem;">
                Add student records to the SQLite database. Each Student ID must be unique.
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("student_registration_form", clear_on_submit=True):
            new_s_id = st.text_input("Student ID / Roll No*", placeholder="e.g., STU102, CS2026")
            new_s_name = st.text_input("Full Name*", placeholder="e.g., Rohit Sharma")
            new_s_course = st.text_input("Class or Course*", value="MSc Computer Science")
            btn_add_student = st.form_submit_button("➕ Register Student", use_container_width=True)

            if btn_add_student:
                ok, msg = database.add_student(new_s_id, new_s_name, new_s_course)
                if ok:
                    st.success(msg)
                    st.session_state['selected_student_id'] = new_s_id.strip().upper()
                    time.sleep(0.3)
                    st.rerun()
                else:
                    st.error(msg)

    with s_col_list:
        search_query = st.text_input("🔍 Search Student Records", placeholder="Search by Student ID, Name, or Course...")
        student_records = database.get_all_students(search_query)

        if not student_records:
            st.info("No matching students found in SQLite database.")
        else:
            df_students = pd.DataFrame(student_records)
            display_students = df_students[["student_id", "name", "class_or_course", "evaluation_count", "average_score", "created_at"]].copy()
            display_students.columns = ["Student ID", "Full Name", "Class / Course", "Total Evaluations", "Avg Score", "Registered On"]
            display_students["Avg Score"] = display_students["Avg Score"].apply(lambda v: f"{v:.1f}" if pd.notnull(v) else "—")
            
            st.dataframe(display_students, use_container_width=True, hide_index=True)

    # Student Inspection & Safe Deletion Section
    st.markdown("---")
    st.markdown("#### 🔍 Student Profile & Associated History")
    
    st_keys = [s["student_id"] for s in student_records] if student_records else []
    if st_keys:
        sel_inspect_col, del_col = st.columns([2.5, 1.5])
        with sel_inspect_col:
            inspect_sid = st.selectbox(
                "Select Student to View Full Profile:",
                options=st_keys,
                format_func=lambda sid: f"{sid} - {next((s['name'] for s in student_records if s['student_id'] == sid), '')}",
                key="inspect_sid_selector"
            )
            
            # Show student details and their evaluations
            s_evals = database.get_evaluations(student_id=inspect_sid)
            if s_evals:
                st.caption(f"Found **{len(s_evals)}** saved evaluation(s) for **{inspect_sid}**:")
                df_se = pd.DataFrame(s_evals)
                disp_se = df_se[["id", "created_at", "attendance", "internal_marks", "assignment_marks", "study_hours", "performance_score", "performance_category"]].copy()
                disp_se.columns = ["#", "Date & Time", "Att (%)", "Int Marks", "Asg Marks", "Study (hrs)", "Score", "Category"]
                disp_se["Score"] = disp_se["Score"].apply(lambda s: f"{s:.1f}")
                st.dataframe(disp_se, use_container_width=True, hide_index=True)
            else:
                st.info(f"Student **{inspect_sid}** has no recorded evaluations yet.")

        with del_col:
            st.markdown(r"""
            <div style="background: var(--card-bg); border: 1px solid #ef4444; border-radius: 14px; padding: 1.1rem; margin-top: 1.8rem;">
                <div style="color: #ef4444; font-weight: 700; font-size: 0.95rem; margin-bottom: 0.3rem;">⚠️ Delete Student Record</div>
                <div style="font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.8rem;">
                    Foreign key cascade will permanently remove this student and all their recorded evaluations.
                </div>
            </div>
            """, unsafe_allow_html=True)
            confirm_del_student = st.checkbox(f"Confirm permanent deletion of {inspect_sid}", key="chk_del_s")
            if st.button("🗑️ Delete Student", key="btn_del_student_action", type="secondary", use_container_width=True):
                if confirm_del_student:
                    ok_del, del_msg = database.delete_student(inspect_sid)
                    if ok_del:
                        st.success(del_msg)
                        time.sleep(0.4)
                        st.rerun()
                    else:
                        st.error(del_msg)
                else:
                    st.warning("Please check the confirmation box before deleting.")


# ==============================================================================
# TAB 3: 📋 EVALUATION HISTORY (FILTER, VIEW DETAILS, CSV EXPORT, SAFE DELETE)
# ==============================================================================
with tab_history:
    st.markdown("### 📋 SQLite Evaluation History & Records")

    # Filter Bar
    f_col1, f_col2, f_col3, f_col4 = st.columns([1.5, 1.2, 1.2, 1])
    
    with f_col1:
        hist_students = database.get_all_students()
        student_filter_opts = ["All Students"] + [s["student_id"] for s in hist_students]
        filter_student = st.selectbox("Filter by Student:", options=student_filter_opts, key="f_hist_student")

    with f_col2:
        category_filter_opts = ["All Categories", "Poor", "Average", "Good", "Excellent"]
        filter_cat = st.selectbox("Filter by Category:", options=category_filter_opts, key="f_hist_category")

    with f_col3:
        filter_date_from = st.date_input("From Date:", value=None, key="f_hist_dfrom")

    with f_col4:
        filter_date_to = st.date_input("To Date:", value=None, key="f_hist_dto")

    # Query filtered evaluations from SQLite
    filtered_evals = database.get_evaluations(
        student_id=filter_student if filter_student != "All Students" else None,
        category=filter_cat if filter_cat != "All Categories" else None,
        date_from=str(filter_date_from) if filter_date_from else None,
        date_to=str(filter_date_to) if filter_date_to else None
    )

    if not filtered_evals:
        st.markdown(r"""
        <div style="text-align: center; padding: 2rem; color: var(--text-muted); font-size: 0.95rem; background: var(--card-bg); border: 1px dashed var(--card-border); border-radius: 14px; margin-top: 1rem;">
            📋 No evaluation records found matching the specified filters.
        </div>
        """, unsafe_allow_html=True)
    else:
        df_hist_all = pd.DataFrame(filtered_evals)
        
        # Action Bar: Total count + CSV Download button
        cnt_col, export_col = st.columns([3, 1.2])
        with cnt_col:
            st.caption(f"Showing **{len(filtered_evals)}** evaluations retrieved from `student_performance.db`.")
        with export_col:
            # Prepare clean CSV export
            csv_export_df = df_hist_all[[
                "id", "created_at", "student_id", "student_name", "class_or_course",
                "attendance", "internal_marks", "assignment_marks", "study_hours",
                "performance_score", "performance_category", "recommendation"
            ]].copy()
            csv_data = csv_export_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export to CSV",
                data=csv_data,
                file_name=f"student_evaluation_history_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )

        # Formatted Display Table
        disp_hist = df_hist_all[[
            "id", "created_at", "student_id", "student_name", "class_or_course",
            "attendance", "internal_marks", "assignment_marks", "study_hours",
            "performance_score", "performance_category"
        ]].copy()
        disp_hist.columns = [
            "#", "Date & Time", "Student ID", "Student Name", "Course",
            "Att (%)", "Int Marks", "Asg Marks", "Study (hrs)", "Score", "Category"
        ]
        disp_hist["Score"] = disp_hist["Score"].apply(lambda s: f"{s:.1f}")
        st.dataframe(disp_hist, use_container_width=True, hide_index=True)

        # Detailed Evaluation Inspector & Delete Option
        st.markdown("---")
        st.markdown("#### 🔍 Individual Evaluation Inspector")
        
        eval_ids = [e["id"] for e in filtered_evals]
        sel_eid_col, del_eid_col = st.columns([2.2, 1.8])

        with sel_eid_col:
            selected_eid = st.selectbox(
                "Select Evaluation ID to inspect full diagnostic breakdown:",
                options=eval_ids,
                format_func=lambda eid: f"Record #{eid} - {next((e['student_name'] for e in filtered_evals if e['id'] == eid), '')} (Score: {next((e['performance_score'] for e in filtered_evals if e['id'] == eid), 0):.1f})",
                key="inspect_eid_selector"
            )
            
            single_eval = database.get_evaluation_by_id(selected_eid)
            if single_eval:
                st.markdown(f"""
                <div class="content-card" style="margin-top: 0.5rem;">
                    <div style="font-weight: 700; font-size: 1.1rem; color: var(--text-primary); margin-bottom: 0.3rem;">
                        Evaluation Record #{single_eval['id']} — {single_eval['student_name']} ({single_eval['student_id']})
                    </div>
                    <div style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.8rem;">
                        Recorded on: {single_eval['created_at']} | Course: {single_eval['class_or_course']}
                    </div>
                    <div style="display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 0.9rem;">
                        <span class="user-chip">📊 Attendance: {single_eval['attendance']}%</span>
                        <span class="user-chip">📝 Internals: {single_eval['internal_marks']}/100</span>
                        <span class="user-chip">📚 Assignments: {single_eval['assignment_marks']}/100</span>
                        <span class="user-chip">⏱ Study: {single_eval['study_hours']} hrs/day</span>
                    </div>
                    <div class="rec-highlight-box">
                        <b>Academic Recommendation:</b><br>{single_eval['recommendation']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Show membership degrees breakdown table for this saved record
                deg_df = fuzzy_system.get_membership_degrees(
                    single_eval['attendance'], single_eval['internal_marks'],
                    single_eval['assignment_marks'], single_eval['study_hours']
                )
                st.caption("Fuzzy Set Membership Degrees computed for this evaluation:")
                st.dataframe(deg_df, use_container_width=True, hide_index=True)

        with del_eid_col:
            st.markdown(r"""
            <div style="background: var(--card-bg); border: 1px solid #ef4444; border-radius: 14px; padding: 1.1rem; margin-top: 1.8rem;">
                <div style="color: #ef4444; font-weight: 700; font-size: 0.95rem; margin-bottom: 0.3rem;">⚠️ Delete Evaluation Record</div>
                <div style="font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.8rem;">
                    Permanently delete this specific evaluation record from the SQLite database.
                </div>
            </div>
            """, unsafe_allow_html=True)
            confirm_del_eval = st.checkbox(f"Confirm permanent deletion of Record #{selected_eid}", key="chk_del_eval")
            if st.button("🗑️ Delete Evaluation Record", key="btn_del_eval_action", type="secondary", use_container_width=True):
                if confirm_del_eval:
                    ok_de, de_msg = database.delete_evaluation(selected_eid)
                    if ok_de:
                        st.success(de_msg)
                        time.sleep(0.4)
                        st.rerun()
                    else:
                        st.error(de_msg)
                else:
                    st.warning("Please check the confirmation box before deleting.")


# ==============================================================================
# TAB 4: 📊 ANALYTICS DASHBOARD (DATABASE AGGREGATIONS)
# ==============================================================================
with tab_analytics:
    st.markdown("### 📊 Database Analytics & Academic Performance Insights")
    
    analytics_data = database.get_dashboard_analytics()

    # 4 Top Metric Cards
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        st.markdown(f"""
        <div class="stat-metric-card">
            <div class="stat-val">{analytics_data['total_students']}</div>
            <div class="stat-lbl">Registered Students</div>
        </div>
        """, unsafe_allow_html=True)
    with m_col2:
        st.markdown(f"""
        <div class="stat-metric-card">
            <div class="stat-val">{analytics_data['total_evaluations']}</div>
            <div class="stat-lbl">Total Evaluations</div>
        </div>
        """, unsafe_allow_html=True)
    with m_col3:
        st.markdown(f"""
        <div class="stat-metric-card">
            <div class="stat-val">{analytics_data['average_score']:.1f}</div>
            <div class="stat-lbl">Overall Average Score</div>
        </div>
        """, unsafe_allow_html=True)
    with m_col4:
        st.markdown(f"""
        <div class="stat-metric-card">
            <div class="stat-val">{analytics_data['highest_score']:.1f}</div>
            <div class="stat-lbl">Highest Recorded Score</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-bottom: 1.2rem;'></div>", unsafe_allow_html=True)

    # Category Distribution Breakdown
    st.markdown("#### 📈 Performance Category Distribution (SQLite Aggregation)")
    tot_evals = analytics_data['total_evaluations']
    cat_counts = analytics_data['category_counts']

    cat_cols = st.columns(4)
    cat_meta = [
        ("Poor (<40)", cat_counts.get("Poor", 0), "#ef4444"),
        ("Average (40–64)", cat_counts.get("Average", 0), "#f59e0b"),
        ("Good (65–84)", cat_counts.get("Good", 0), "#3b82f6"),
        ("Excellent (≥85)", cat_counts.get("Excellent", 0), "#10b981")
    ]

    for col, (label, count, color) in zip(cat_cols, cat_meta):
        pct = (count / tot_evals * 100) if tot_evals > 0 else 0
        with col:
            st.markdown(f"""
            <div class="content-card" style="text-align: center; border-top: 4px solid {color};">
                <div style="font-size: 0.85rem; font-weight: 600; color: var(--text-muted);">{label}</div>
                <div style="font-size: 2.1rem; font-weight: 800; color: {color}; margin: 0.3rem 0;">{count}</div>
                <div style="font-size: 0.84rem; color: var(--text-secondary);">{pct:.1f}% of total</div>
            </div>
            """, unsafe_allow_html=True)

    # Recent Activity Table
    st.markdown("#### ⏱️ Recent Evaluations Log")
    recent_evals = database.get_evaluations()[:8]
    if recent_evals:
        df_rec = pd.DataFrame(recent_evals)
        disp_rec = df_rec[["id", "created_at", "student_id", "student_name", "performance_score", "performance_category"]].copy()
        disp_rec.columns = ["#", "Date & Time", "Student ID", "Student Name", "Score", "Category"]
        disp_rec["Score"] = disp_rec["Score"].apply(lambda s: f"{s:.1f}")
        st.dataframe(disp_rec, use_container_width=True, hide_index=True)
    else:
        st.info("No evaluations recorded yet.")


# ==============================================================================
# TAB 5: ⚙️ DATABASE & VIVA TOOLS
# ==============================================================================
with tab_db:
    st.markdown("### ⚙️ SQLite Database Administration & Viva Presentation Guide")

    db_meta = database.get_db_info()

    db_col1, db_col2 = st.columns([1.5, 1.5])

    with db_col1:
        st.markdown(f"""
        <div class="content-card">
            <div style="font-weight: 700; font-size: 1.15rem; color: var(--text-primary); margin-bottom: 0.6rem;">
                📂 Database Storage Metadata
            </div>
            <div style="font-size: 0.88rem; line-height: 1.8; color: var(--text-secondary);">
                • <b>Engine:</b> SQLite 3 (Python built-in standard library)<br>
                • <b>Database File:</b> <code>student_performance.db</code><br>
                • <b>Absolute Path:</b><br>
                <code style="word-break: break-all; font-size: 0.82rem;">{db_meta['path']}</code><br>
                • <b>Database Size:</b> <b>{db_meta['size_kb']} KB</b><br>
                • <b>Total Student Rows:</b> <b>{db_meta['student_count']}</b><br>
                • <b>Total Evaluation Rows:</b> <b>{db_meta['evaluation_count']}</b><br>
                • <b>Foreign Key Enforcement:</b> <code>PRAGMA foreign_keys = ON;</code>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### 💾 Database Online Backup")
        st.caption("Creates an atomic, non-locking backup using the `sqlite3.Connection.backup` API.")
        if st.button("📦 Create Safe Database Backup Now", key="btn_backup_db", use_container_width=True):
            ok_b, b_path = database.backup_database()
            if ok_b:
                st.success(f"✅ Backup created successfully!\nSaved at:\n`{b_path}`")
            else:
                st.error(f"Backup failed: {b_path}")

    with db_col2:
        st.markdown(r"""
        <div class="content-card">
            <div style="font-weight: 700; font-size: 1.15rem; color: var(--text-primary); margin-bottom: 0.6rem;">
                🎓 DB Browser for SQLite — Viva Inspection Guide
            </div>
            <div style="font-size: 0.86rem; line-height: 1.6; color: var(--text-secondary);">
                <b>How to demonstrate SQLite integration to examiners during project viva:</b>
                <ol style="margin-left: 1.2rem; padding-left: 0; margin-top: 0.4rem;">
                    <li>Download & open <b>DB Browser for SQLite</b> (free open-source tool).</li>
                    <li>Click <b>Open Database</b> and navigate to:<br>
                    <code>student_fuzzy_system/data/student_performance.db</code></li>
                    <li>Navigate to <b>Database Structure</b> tab to demonstrate:
                        <ul>
                            <li><code>students</code> table (Primary Key: <code>id</code>, Unique: <code>student_id</code>)</li>
                            <li><code>evaluations</code> table with Foreign Key pointing to <code>students(student_id)</code></li>
                        </ul>
                    </li>
                    <li>Navigate to <b>Browse Data</b> tab to view all evaluations with fuzzy scores, timestamps, and parameters.</li>
                    <li>Navigate to <b>Execute SQL</b> tab to show live relational queries:
                        <pre style="background: var(--input-badge-bg); padding: 0.4rem; border-radius: 6px; font-size: 0.78rem;">SELECT s.name, e.performance_score, e.performance_category
FROM evaluations e
JOIN students s ON e.student_id = s.student_id
ORDER BY e.performance_score DESC;</pre>
                    </li>
                </ol>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# 7. CLEAN FOOTER
# ------------------------------------------------------------------------------
st.markdown(r"""
<div class="project-footer">
    Student Performance Evaluation System | Computational Intelligence Project (SQLite Integrated)
</div>
""", unsafe_allow_html=True)
