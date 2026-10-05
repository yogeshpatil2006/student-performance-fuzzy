"""
================================================================================
Student Performance Evaluation System Using Fuzzy Logic
MSc Computer Science - Computational Intelligence (CI) Project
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
from datetime import datetime
import fuzzy_system

# ------------------------------------------------------------------------------
# 1. PAGE CONFIGURATION
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="Student Performance Evaluation System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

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

    /* Global Typography Adaptation */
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

    /* Top Navigation Header */
    .top-header-bar {{
        background: var(--header-bg);
        border: 1px solid var(--card-border);
        border-radius: 16px;
        padding: 0.85rem 1.4rem;
        margin-bottom: 1.2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: var(--card-shadow);
        transition: background-color 0.35s ease, border-color 0.35s ease;
        animation: heroSlideDown 0.5s ease-out;
    }}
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

    /* Dashboard Home Welcome Card */
    .welcome-card {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1.4rem;
        box-shadow: var(--card-shadow);
        animation: cardFadeSlideUp 0.5s ease-out;
        transition: background-color 0.35s ease, border-color 0.35s ease;
    }}
    .stat-metric-card {{
        background: var(--stat-bg);
        border: 1px solid var(--stat-border);
        border-radius: 14px;
        padding: 1rem 1.1rem;
        text-align: center;
        box-shadow: var(--card-shadow);
        transition: transform 0.25s ease, border-color 0.25s ease;
    }}
    .stat-metric-card:hover {{
        transform: translateY(-2px);
        border-color: var(--accent-blue);
    }}
    .stat-val {{
        font-size: 1.8rem;
        font-weight: 800;
        color: var(--accent-blue);
        line-height: 1.2;
    }}
    .stat-lbl {{
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.04em;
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
        padding: 1.3rem 1.4rem 1rem 1.4rem;
        box-shadow: var(--card-shadow);
        transition: transform 0.28s cubic-bezier(0.34, 1.56, 0.64, 1), 
                    box-shadow 0.28s ease, 
                    border-color 0.28s ease,
                    background-color 0.35s ease;
        margin-bottom: 1rem;
    }}
    .input-card-container:hover {{
        transform: translateY(-4px);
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
        transition: background-color 0.2s ease, color 0.2s ease;
    }}
    .input-card-container:hover .input-unit-badge {{
        background-color: var(--rec-highlight-bg);
        color: var(--accent-blue);
        border-color: var(--accent-blue);
    }}
    .input-caption {{
        font-size: 0.82rem;
        color: var(--text-muted);
        margin-bottom: 0.3rem;
    }}

    /* Result Cards */
    .result-score-card {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 20px;
        padding: 2rem 1.8rem;
        text-align: center;
        box-shadow: var(--card-shadow);
        animation: resultCardReveal 0.55s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        transition: transform 0.28s ease, box-shadow 0.28s ease, background-color 0.35s ease;
    }}
    .result-score-card:hover {{
        transform: translateY(-3px);
        box-shadow: var(--card-shadow-hover);
    }}
    .score-label {{
        font-size: 0.95rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--text-muted);
        margin-bottom: 0.3rem;
    }}
    .score-number {{
        font-size: 4.2rem;
        font-weight: 800;
        line-height: 1;
        letter-spacing: -0.04em;
        margin: 0.4rem 0;
        font-variant-numeric: tabular-nums;
    }}
    .score-total {{
        font-size: 1.4rem;
        font-weight: 600;
        color: var(--text-muted);
    }}
    .category-pill {{
        display: inline-block;
        padding: 0.48rem 1.5rem;
        border-radius: 999px;
        font-size: 1.15rem;
        font-weight: 700;
        color: #ffffff !important;
        letter-spacing: 0.02em;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.2);
        margin-top: 0.6rem;
        animation: badgePop 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) 0.2s both;
    }}

    /* Custom Gradient Progress Bar */
    .progress-container {{
        width: 100%;
        height: 12px;
        background-color: var(--progress-track);
        border-radius: 999px;
        overflow: hidden;
        margin: 1.1rem 0 0.4rem 0;
        border: 1px solid var(--progress-border);
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
    }}
    .progress-bar-fill {{
        height: 100%;
        border-radius: 999px;
        transition: width 0.7s cubic-bezier(0.16, 1, 0.3, 1);
        box-shadow: 0 0 10px rgba(37, 99, 235, 0.4);
    }}

    .recommendation-card {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 20px;
        padding: 1.6rem 1.8rem;
        box-shadow: var(--card-shadow);
        animation: resultCardReveal 0.55s cubic-bezier(0.16, 1, 0.3, 1) 0.1s both;
        transition: background-color 0.35s ease, border-color 0.35s ease;
    }}
    .rec-header {{
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--text-primary) !important;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }}
    .rec-highlight-box {{
        background: var(--rec-highlight-bg);
        border-left: 4px solid var(--rec-highlight-border);
        padding: 0.85rem 1.1rem;
        border-radius: 0 12px 12px 0;
        font-size: 0.94rem;
        color: var(--text-primary);
        line-height: 1.55;
        margin-bottom: 1.1rem;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.02);
    }}
    .diagnostic-item {{
        display: flex;
        align-items: flex-start;
        gap: 0.65rem;
        padding: 0.55rem 0.65rem;
        border-radius: 10px;
        font-size: 0.88rem;
        color: var(--text-secondary);
        border-bottom: 1px solid var(--diag-border);
        transition: background-color 0.2s ease, transform 0.2s ease;
    }}
    .diagnostic-item:hover {{
        background-color: var(--diag-item-hover);
        transform: translateX(3px);
    }}

    /* Pre-evaluation placeholder card */
    .placeholder-card {{
        background: var(--card-bg);
        border: 2px dashed var(--card-border);
        border-radius: 20px;
        padding: 2.8rem 1.8rem;
        text-align: center;
        color: var(--text-muted);
        margin: 1.2rem 0;
        animation: cardFadeSlideUp 0.5s ease-out;
        transition: border-color 0.25s ease, transform 0.25s ease, background-color 0.35s ease;
    }}
    .placeholder-card:hover {{
        border-color: var(--card-border-hover);
        transform: translateY(-2px);
    }}

    /* 7-Step Pipeline Process Flow */
    .flow-wrapper {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 20px;
        padding: 1.4rem 1.5rem;
        box-shadow: var(--card-shadow);
        margin: 1.5rem 0;
        animation: cardFadeSlideUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.25s both;
        transition: background-color 0.35s ease, border-color 0.35s ease;
    }}
    .flow-title {{
        font-size: 1.05rem;
        font-weight: 700;
        color: var(--text-primary) !important;
        margin-bottom: 0.9rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}
    .flow-steps {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.4rem;
    }}
    .flow-step-box {{
        flex: 1 1 125px;
        background: var(--flow-step-bg);
        border: 1px solid var(--flow-step-border);
        border-radius: 14px;
        padding: 0.85rem 0.55rem;
        text-align: center;
        transition: transform 0.28s cubic-bezier(0.34, 1.56, 0.64, 1), 
                    box-shadow 0.28s ease, 
                    border-color 0.28s ease,
                    background-color 0.35s ease;
        cursor: default;
    }}
    .flow-step-box:hover {{
        transform: translateY(-4px) scale(1.02);
        box-shadow: var(--card-shadow-hover);
        border-color: var(--accent-blue);
    }}
    .flow-arrow {{
        color: var(--flow-arrow);
        font-weight: 800;
        font-size: 1.2rem;
        user-select: none;
    }}

    /* Primary Action Button */
    div.stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 0.85rem 2.2rem !important;
        font-size: 1.12rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.01em !important;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.35) !important;
        transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), 
                    box-shadow 0.22s ease, 
                    filter 0.22s ease !important;
        cursor: pointer !important;
    }}
    div.stButton > button[kind="primary"]:hover {{
        transform: translateY(-3px) scale(1.015) !important;
        box-shadow: 0 10px 28px rgba(37, 99, 235, 0.5) !important;
        filter: brightness(1.05) !important;
    }}
    div.stButton > button[kind="primary"]:active {{
        transform: translateY(0) scale(0.985) !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3) !important;
    }}

    /* Secondary Buttons (Presets, Logout, Reset) */
    div.stButton > button:not([kind="primary"]) {{
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        border: 1px solid var(--btn-secondary-border) !important;
        background-color: var(--btn-secondary-bg) !important;
        color: var(--btn-secondary-text) !important;
        transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), 
                    border-color 0.22s ease, 
                    background-color 0.22s ease, 
                    box-shadow 0.22s ease,
                    color 0.22s ease !important;
    }}
    div.stButton > button:not([kind="primary"]):hover {{
        border-color: var(--btn-secondary-hover-border) !important;
        color: var(--btn-secondary-hover-text) !important;
        background-color: var(--btn-secondary-hover-bg) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.15) !important;
    }}
    div.stButton > button:not([kind="primary"]):active {{
        transform: translateY(0) !important;
    }}

    /* Expanders */
    details {{
        border-radius: 16px !important;
        border: 1px solid var(--expander-border) !important;
        background-color: var(--expander-bg) !important;
        box-shadow: var(--card-shadow) !important;
        transition: box-shadow 0.25s ease, border-color 0.25s ease, background-color 0.35s ease !important;
        margin-bottom: 0.8rem !important;
    }}
    details:hover {{
        border-color: var(--card-border-hover) !important;
        box-shadow: var(--card-shadow-hover) !important;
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
        transition: color 0.3s ease, border-color 0.3s ease;
    }}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# 5. DEMO LOGIN SCREEN (IF NOT LOGGED IN)
# ------------------------------------------------------------------------------
if not st.session_state['logged_in']:
    # Top theme switcher on login page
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

    # Centered Login Card
    col_space1, col_card, col_space2 = st.columns([1, 1.4, 1])
    with col_card:
        st.markdown(r"""
        <div class="login-container-card">
            <div style="font-size: 2.8rem; margin-bottom: 0.4rem;">🎓</div>
            <div style="font-size: 1.55rem; font-weight: 800; color: var(--text-primary); margin-bottom: 0.25rem;">
                Student Performance Evaluation System
            </div>
            <div style="font-size: 0.95rem; font-weight: 500; color: var(--text-muted); margin-bottom: 1.2rem;">
                Fuzzy Logic Based Academic Evaluation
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
        Student Performance Evaluation System | Computational Intelligence Project
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ==============================================================================
# 6. MAIN APPLICATION DASHBOARD (LOGGED-IN VIEW)
# ==============================================================================

# ------------------------------------------------------------------------------
# 6.0 STATE MANAGEMENT CALLBACKS (RUNS BEFORE WIDGET INSTANTIATION)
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
    st.session_state['attendance'] = 75
    st.session_state['internal'] = 68
    st.session_state['assignment'] = 72
    st.session_state['study_hours'] = 5

def clear_session_history():
    st.session_state['evaluation_history'] = []


# ------------------------------------------------------------------------------
# 6.1 POLISHED TOP HEADER BAR
# ------------------------------------------------------------------------------
head_col1, head_col2 = st.columns([3.8, 2.2])

with head_col1:
    st.markdown(r"""
    <div style="padding: 0.4rem 0;">
        <div class="header-title-text">🎓 Student Performance Evaluation System</div>
        <div class="header-subtitle-text">Fuzzy Logic Based Academic Evaluation</div>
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

st.markdown("<div style='margin-bottom: 0.6rem;'></div>", unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# 6.2 DASHBOARD / HOME WELCOME SECTION & QUICK STATS
# ------------------------------------------------------------------------------
history = st.session_state.get('evaluation_history', [])
valid_scores = [h.get('score') for h in history if isinstance(h, dict) and h.get('score') is not None]
total_evals = len(valid_scores)
latest_score = f"{valid_scores[-1]:.1f}" if total_evals > 0 else "—"
avg_score = f"{np.mean(valid_scores):.1f}" if total_evals > 0 else "—"

dash_col1, dash_col2 = st.columns([2.5, 1.5])

with dash_col1:
    st.markdown(r"""
    <div class="welcome-card">
        <div style="font-size: 1.25rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.3rem;">
            Welcome, Student! 👋
        </div>
        <div style="font-size: 0.92rem; color: var(--text-secondary); line-height: 1.5;">
            Evaluate academic standing using a <b>Mamdani Fuzzy Inference System (FIS)</b>. 
            Adjust student parameters below or choose a sample profile, then click <b>Evaluate Performance</b> to compute continuous grading scores with Centroid defuzzification.
        </div>
    </div>
    """, unsafe_allow_html=True)

with dash_col2:
    st_col1, st_col2, st_col3 = st.columns(3)
    with st_col1:
        st.markdown(f"""
        <div class="stat-metric-card">
            <div class="stat-val">{total_evals}</div>
            <div class="stat-lbl">Evaluations</div>
        </div>
        """, unsafe_allow_html=True)
    with st_col2:
        st.markdown(f"""
        <div class="stat-metric-card">
            <div class="stat-val">{latest_score}</div>
            <div class="stat-lbl">Latest Score</div>
        </div>
        """, unsafe_allow_html=True)
    with st_col3:
        st.markdown(f"""
        <div class="stat-metric-card">
            <div class="stat-val">{avg_score}</div>
            <div class="stat-lbl">Session Avg</div>
        </div>
        """, unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# 6.3 QUICK ACADEMIC PROFILES (DEMO PRESETS - POPULATE ONLY, NO AUTO-EVALUATION)
# ------------------------------------------------------------------------------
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


# ------------------------------------------------------------------------------
# 6.4 STUDENT ACADEMIC PARAMETERS GRID (CLEAN 2x2 CARDS)
# ------------------------------------------------------------------------------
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
        <div class="input-caption">Classroom regularity & attendance record: Low (0–50%), Medium (35–85%), High (70–100%)</div>
    </div>
    """, unsafe_allow_html=True)
    attendance = st.slider(
        "Attendance Percentage",
        min_value=0,
        max_value=100,
        step=1,
        label_visibility="collapsed",
        key="attendance"
    )

    # Card 2: Assignment Marks
    st.markdown(r"""
    <div class="input-card-container">
        <div class="input-header">
            <span class="input-label">📚 Assignment Marks</span>
            <span class="input-unit-badge">0 – 100</span>
        </div>
        <div class="input-caption">Continuous coursework, homework & practicals: Low (0–50), Medium (35–85), High (70–100)</div>
    </div>
    """, unsafe_allow_html=True)
    assignment = st.slider(
        "Assignment Marks",
        min_value=0,
        max_value=100,
        step=1,
        label_visibility="collapsed",
        key="assignment"
    )

with col_in2:
    # Card 3: Internal Marks
    st.markdown(r"""
    <div class="input-card-container">
        <div class="input-header">
            <span class="input-label">📝 Internal Marks</span>
            <span class="input-unit-badge">0 – 100</span>
        </div>
        <div class="input-caption">Periodic internal examination tests: Low (0–50), Medium (35–85), High (70–100)</div>
    </div>
    """, unsafe_allow_html=True)
    internal = st.slider(
        "Internal Examination Marks",
        min_value=0,
        max_value=100,
        step=1,
        label_visibility="collapsed",
        key="internal"
    )

    # Card 4: Study Hours
    st.markdown(r"""
    <div class="input-card-container">
        <div class="input-header">
            <span class="input-label">⏱ Study Hours</span>
            <span class="input-unit-badge">0 – 12 hours/day</span>
        </div>
        <div class="input-caption">Dedicated independent self-study per day: Low (0–5 hrs), Medium (3–9 hrs), High (7–12 hrs)</div>
    </div>
    """, unsafe_allow_html=True)
    study_hours = st.slider(
        "Daily Study Hours",
        min_value=0,
        max_value=12,
        step=1,
        label_visibility="collapsed",
        key="study_hours"
    )


# ------------------------------------------------------------------------------
# 6.5 PROMINENT EVALUATE BUTTON (EXECUTES ONLY ON CLICK)
# ------------------------------------------------------------------------------
st.markdown("<div style='margin-top: 0.4rem;'></div>", unsafe_allow_html=True)
btn_col1, btn_col2, btn_col3 = st.columns([1, 2, 1])
with btn_col2:
    evaluate_clicked = st.button("⚡ Evaluate Performance", type="primary", key="btn_evaluate", use_container_width=True)

if evaluate_clicked:
    st.session_state['has_evaluated'] = True
    st.session_state['animate_score'] = True
    with st.spinner("Computing Mamdani Fuzzy Inference & Centroid Defuzzification..."):
        time.sleep(0.2)

    eval_result = fuzzy_system.evaluate_student(attendance, internal, assignment, study_hours)
    st.session_state['last_eval_result'] = eval_result

    # Append to history with consistent lowercase dictionary keys
    new_entry = {
        "id": len(st.session_state['evaluation_history']) + 1,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "attendance": attendance,
        "internal": internal,
        "assignment": assignment,
        "study_hours": study_hours,
        "score": eval_result["score"],
        "category": eval_result["category"]
    }
    st.session_state['evaluation_history'].append(new_entry)


# ------------------------------------------------------------------------------
# 6.6 RESULTS DASHBOARD SECTION
# ------------------------------------------------------------------------------
st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)

if not st.session_state.get('has_evaluated', False) or st.session_state.get('last_eval_result') is None:
    # Clean & Simple placeholder empty state before explicit user evaluation
    st.markdown(r"""
    <div class="placeholder-card">
        <div style="font-size: 2.2rem; margin-bottom: 0.4rem;">🎯</div>
        <div style="font-size: 1.25rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.35rem;">Ready to evaluate</div>
        <div style="font-size: 0.95rem; max-width: 520px; margin: 0 auto; color: var(--text-muted);">
            Enter academic details and click <b>Evaluate Performance</b>.
        </div>
    </div>
    """, unsafe_allow_html=True)

else:
    eval_result = st.session_state['last_eval_result']
    score = eval_result["score"]
    category = eval_result["category"]
    overview_rec = eval_result["overview_recommendation"]
    diagnostics = eval_result["diagnostics"]
    df_membership = eval_result["membership_df"]

    # Category gradient colors
    category_gradients = {
        "Poor": "linear-gradient(135deg, #ef4444 0%, #dc2626 100%)",
        "Average": "linear-gradient(135deg, #f59e0b 0%, #d97706 100%)",
        "Good": "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
        "Excellent": "linear-gradient(135deg, #10b981 0%, #059669 100%)"
    }
    category_text_colors = {
        "Poor": "#ef4444",
        "Average": "#f59e0b",
        "Good": "#3b82f6" if is_dark else "#2563eb",
        "Excellent": "#10b981"
    }

    badge_gradient = category_gradients.get(category, "linear-gradient(135deg, #3b82f6, #2563eb)")
    score_color = category_text_colors.get(category, "#2563eb")

    def build_score_card_html(display_score, pct_val):
        return f"""
        <div class="result-score-card">
            <div class="score-label">🎯 Performance Score</div>
            <div class="score-number" style="color: {score_color};">
                {display_score:.1f}<span class="score-total">/100</span>
            </div>
            <div>
                <span class="category-pill" style="background: {badge_gradient};">
                    {category} Performance
                </span>
            </div>
            <div class="progress-container">
                <div class="progress-bar-fill" style="width: {pct_val:.1f}%; background: {badge_gradient};"></div>
            </div>
            <div style="font-size: 0.8rem; color: var(--text-muted); margin-top: 0.7rem;">
                Calculated via Centroid (Center of Gravity) Defuzzification
            </div>
        </div>
        """

    res_col1, res_col2 = st.columns([1.15, 1.85])

    with res_col1:
        score_slot = st.empty()

        # Score count-up and progress fill animation
        if st.session_state.get('animate_score', False):
            anim_steps = 14
            for step_i in range(1, anim_steps + 1):
                interp_score = (score * step_i) / anim_steps
                interp_pct = min(100.0, interp_score)
                score_slot.markdown(
                    build_score_card_html(interp_score, interp_pct),
                    unsafe_allow_html=True
                )
                time.sleep(0.015)
            st.session_state['animate_score'] = False

        score_slot.markdown(
            build_score_card_html(score, score),
            unsafe_allow_html=True
        )

    with res_col2:
        st.markdown(f"""
        <div class="recommendation-card">
            <div class="rec-header">💡 Academic Diagnostics & Recommendation</div>
            <div class="rec-highlight-box">
                {overview_rec}
            </div>
            <div style="font-weight: 600; font-size: 0.9rem; color: var(--text-muted); margin-bottom: 0.35rem;">
                Parameter-wise Feedback:
            </div>
        """, unsafe_allow_html=True)

        for diag in diagnostics:
            st.markdown(f"""
            <div class="diagnostic-item">
                <span>📌</span>
                <span>{diag}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # Reset / New Evaluation Action Row
    st.markdown("<div style='margin-top: 0.8rem;'></div>", unsafe_allow_html=True)
    r_col1, r_col2, r_col3 = st.columns([1.5, 1, 1.5])
    with r_col2:
        st.button("🔄 New Evaluation / Reset", key="btn_reset_eval", on_click=reset_evaluation_state, use_container_width=True)


# ------------------------------------------------------------------------------
# 6.7 SESSION EVALUATION HISTORY SECTION (CRASH-PROOF & CLEAN FORMATTING)
# ------------------------------------------------------------------------------
st.markdown("---")
st.markdown("### 📋 Session Evaluation History")

if len(st.session_state.get('evaluation_history', [])) == 0:
    st.markdown(r"""
    <div style="text-align: center; padding: 1.5rem; color: var(--text-muted); font-size: 0.95rem; background: var(--card-bg); border: 1px dashed var(--card-border); border-radius: 14px; margin-top: 0.5rem;">
        📋 No evaluations yet. Adjust the inputs and click <b>⚡ Evaluate Performance</b>.
    </div>
    """, unsafe_allow_html=True)
else:
    hist_head_col, hist_btn_col = st.columns([4, 1.2])
    with hist_head_col:
        st.caption("Records evaluations performed during your current active session.")
    with hist_btn_col:
        st.button("🗑️ Clear History", key="btn_clear_hist", on_click=clear_session_history, use_container_width=True)

    display_rows = []
    for h in st.session_state['evaluation_history']:
        display_rows.append({
            "#": h.get("id", len(display_rows) + 1),
            "Time": h.get("timestamp", "—"),
            "Attendance (%)": f"{h.get('attendance', 0)}%",
            "Internal Marks": h.get("internal", 0),
            "Assignment Marks": h.get("assignment", 0),
            "Study Hours": f"{h.get('study_hours', 0)} hrs",
            "Performance Score": f"{h.get('score', 0):.1f}",
            "Category": h.get("category", "—"),
        })
    df_hist = pd.DataFrame(display_rows)
    st.dataframe(df_hist, use_container_width=True, hide_index=True)


# ------------------------------------------------------------------------------
# 6.8 EXPANDABLE FUZZY LOGIC EDUCATIONAL SECTIONS
# ------------------------------------------------------------------------------
st.markdown("---")
st.markdown("### 📚 Computational Intelligence & Fuzzy Logic Details")

# Expander 1: How Fuzzy Evaluation Works (7 connected steps)
with st.expander("⚙️ 1. How Fuzzy Evaluation Works (Pipeline Flow)", expanded=False):
    st.markdown(r"""
    <div class="flow-wrapper">
        <div class="flow-title">Pipeline Architecture:</div>
        <div class="flow-steps">
            <div class="flow-step-box">
                <div style="font-size: 1.3rem;">📥</div>
                <div style="font-weight: 700; font-size: 0.82rem; margin: 3px 0;">1. Input Data</div>
                <div style="font-size: 0.74rem; color: var(--text-muted);">Crisp Metrics</div>
            </div>
            <div class="flow-arrow">➔</div>
            <div class="flow-step-box">
                <div style="font-size: 1.3rem;">📐</div>
                <div style="font-weight: 700; font-size: 0.82rem; margin: 3px 0;">2. Fuzzification</div>
                <div style="font-size: 0.74rem; color: var(--text-muted);">Linguistic Terms</div>
            </div>
            <div class="flow-arrow">➔</div>
            <div class="flow-step-box">
                <div style="font-size: 1.3rem;">📈</div>
                <div style="font-weight: 700; font-size: 0.82rem; margin: 3px 0;">3. Membership Funcs</div>
                <div style="font-size: 0.74rem; color: var(--text-muted);">Triangular Sets</div>
            </div>
            <div class="flow-arrow">➔</div>
            <div class="flow-step-box">
                <div style="font-size: 1.3rem;">📜</div>
                <div style="font-weight: 700; font-size: 0.82rem; margin: 3px 0;">4. IF-THEN Rules</div>
                <div style="font-size: 0.74rem; color: var(--text-muted);">23 Knowledge Rules</div>
            </div>
            <div class="flow-arrow">➔</div>
            <div class="flow-step-box">
                <div style="font-size: 1.3rem;">🧠</div>
                <div style="font-weight: 700; font-size: 0.82rem; margin: 3px 0;">5. Fuzzy Inference</div>
                <div style="font-size: 0.74rem; color: var(--text-muted);">Mamdani Min-Max</div>
            </div>
            <div class="flow-arrow">➔</div>
            <div class="flow-step-box">
                <div style="font-size: 1.3rem;">⚖️</div>
                <div style="font-weight: 700; font-size: 0.82rem; margin: 3px 0;">6. Defuzzification</div>
                <div style="font-size: 0.74rem; color: var(--text-muted);">Centroid (COG)</div>
            </div>
            <div class="flow-arrow">➔</div>
            <div class="flow-step-box" style="border-color: var(--accent-blue); background: var(--rec-highlight-bg);">
                <div style="font-size: 1.3rem;">🎯</div>
                <div style="font-weight: 700; color: var(--accent-blue) !important; font-size: 0.82rem; margin: 3px 0;">7. Final Performance</div>
                <div style="font-size: 0.74rem; color: var(--accent-blue) !important;">Score (0–100)</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(r"""
    **Theoretical Stage Descriptions:**
    1. **Input Data**: Crisp numerical values entered by the user ($Attendance \in [0, 100]\%$, $Internals \in [0, 100]$, $Assignments \in [0, 100]$, $Study \in [0, 12]\text{ hrs}$).
    2. **Fuzzification**: Converts crisp real numbers into degrees of membership $\mu \in [0, 1]$ across linguistic sets (*Low*, *Medium*, *High*).
    3. **Membership Functions**: Uses triangular membership functions (`trimf`) characterized by triplets $[a, b, c]$.
    4. **IF-THEN Rules**: Knowledge base capturing domain rules connecting academic factors to performance levels.
    5. **Fuzzy Inference**: Evaluates active rules via Mamdani Min-Max compositional logic ($\min$ for AND, $\max$ for OR).
    6. **Defuzzification**: Converts the aggregated fuzzy output set back into a crisp performance score using the **Centroid (Center of Gravity)** method:
       $$z^* = \frac{\int z \cdot \mu_C(z) \, dz}{\int \mu_C(z) \, dz}$$
    7. **Final Performance**: Classified into **Poor** ($<40$), **Average** ($40–64$), **Good** ($65–84$), and **Excellent** ($\ge 85$).
    """)

# Expander 2: Fuzzy Rules Applied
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

# Expander 3: Fuzzy Membership Function Graphs (Theme Adaptive Matplotlib)
with st.expander("📈 3. Fuzzy Membership Function Visualizations", expanded=False):
    st.caption("Matplotlib subplots showing input membership curves and the output centroid marker, automatically matched to your theme.")
    last_eval = st.session_state.get('last_eval_result')
    current_score = last_eval["score"] if (st.session_state.get('has_evaluated') and last_eval) else None
    fig = fuzzy_system.plot_membership_functions(
        attendance_val=attendance,
        internal_val=internal,
        assignment_val=assignment,
        study_val=study_hours,
        defuzz_score=current_score,
        dark_mode=is_dark
    )
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# Expander 4: About Project
with st.expander("ℹ️ 4. About Project & Viva Summary", expanded=False):
    st.markdown("""
    - **Project Title:** Student Performance Evaluation System Using Fuzzy Logic
    - **Objective:** Model real-world academic performance appraisal by handling subjective, continuous inputs (Attendance, Exam Marks, Continuous Assessment, Study Hours) through computational intelligence.
    - **Core AI/CI Technique:** Mamdani Fuzzy Inference System (FIS) with Triangular Membership Functions (`trimf`) and Centroid Defuzzification (Center of Gravity).
    - **Technology Stack:** Python, Streamlit, Scikit-Fuzzy (`skfuzzy`), NumPy, Pandas, Matplotlib, SciPy.
    - **Why Fuzzy Logic for Viva?** Crisp systems enforce brittle cutoffs (e.g. 74.9% failing a 75% attendance rule). Fuzzy logic enables gradual membership transitions, mirroring human grading fairness.
    """)

# ------------------------------------------------------------------------------
# 7. CLEAN FOOTER
# ------------------------------------------------------------------------------
st.markdown(r"""
<div class="project-footer">
    Student Performance Evaluation System | Computational Intelligence Project
</div>
""", unsafe_allow_html=True)
