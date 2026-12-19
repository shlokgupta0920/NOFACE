import streamlit as st
import streamlit.components.v1 as components
import secrets
import os
import html
import json
from datetime import datetime, timezone
from dotenv import load_dotenv
from supabase import create_client

# =========================================================
# 1. PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="NOFACE | Global Chat",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# 2. SUPABASE CONFIG
# =========================================================
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase credentials missing. Check your .env file.")
    st.stop()

@st.cache_resource
def get_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

try:
    supabase = get_supabase()
except Exception as exc:
    st.error(f"Could not connect to Supabase: {exc}")
    st.stop()

# =========================================================
# 3. ANONYMOUS ID
# =========================================================
if "anonymous_id" not in st.session_state:
    st.session_state.anonymous_id = (
        "Anonymous #" + secrets.token_hex(3).upper()
    )

anonymous_id = st.session_state.anonymous_id

# Each new Streamlit session starts with an empty chat view.
if "chat_joined_at" not in st.session_state:
    st.session_state.chat_joined_at = datetime.now(timezone.utc).isoformat()

chat_joined_at = st.session_state.chat_joined_at

# =========================================================
# 4. CUSTOM CSS
# =========================================================
st.markdown(
    """
    <style>
    #MainMenu, footer, header { visibility: hidden; }

    .stApp { background: #08090a; color: #f3f3f1; }
    .block-container { max-width: 1460px; padding: 2rem 2.8rem 2.2rem; }
    [data-testid="stHorizontalBlock"] { gap: 1.8rem; align-items: stretch; }
    .brand { color: #f7f7f5; font-size: 45px; font-weight: 800; letter-spacing: 11px; line-height: 1; }
    .subtitle { color: #85898c; font-size: 9px; letter-spacing: 3.2px; margin-top: 11px; }
    .identity {
        background: linear-gradient(145deg, #191c1f, #101214);
        border: 1px solid #34383c; border-radius: 19px; padding: 23px;
        color: #f1f1ef; font-size: 15px; margin: 10px 0 27px; min-height: 105px;
        box-shadow: 0 16px 40px rgba(0,0,0,.16);
    }
    .section-label { color: #85898c; font-size: 9px; font-weight: 750; letter-spacing: 2.5px; margin: 8px 0 11px; }
    div[data-testid="stForm"] { background: #111416; border: 1px solid #34383c; border-radius: 18px; padding: 17px; box-shadow: 0 14px 38px rgba(0,0,0,.15); }
    div[data-testid="stTextInput"] input {
        background: #1a1d20; color: #f5f5f3; border: 1px solid #41464a;
        border-radius: 12px; min-height: 54px; font-size: 14px;
    }
    div[data-testid="stTextInput"] input:focus { border-color: #c4c6c2; box-shadow: 0 0 0 1px #c4c6c2; }
    div[data-testid="stFormSubmitButton"] button {
        background: #f0f0ed; color: #101112; border: 1px solid #f0f0ed;
        border-radius: 12px; min-height: 52px; font-weight: 750;
        transition: background .18s ease, transform .18s ease;
    }
    div[data-testid="stFormSubmitButton"] button:hover { background: #d8d9d5; border-color: #d8d9d5; color: #101112; transform: translateY(-1px); }
    div[data-testid="stMarkdown"] h2, div[data-testid="stMarkdown"] h3 { color: #f1f1ef; letter-spacing: -.6px; }
    .stAlert { border-radius: 12px; }
    @media (max-width: 900px) {
        .block-container { padding: 1.4rem 1.2rem 2rem; }
        [data-testid="stHorizontalBlock"] { gap: 1.2rem; }
        .brand { font-size: 38px; letter-spacing: 8px; }
    }
    @media (max-width: 600px) {
        .block-container { padding: 1rem .85rem 1.5rem; }
        .brand { font-size: 33px; letter-spacing: 7px; }
        .subtitle { font-size: 8px; letter-spacing: 2.4px; }
        div[data-testid="stForm"] { padding: 13px; }
        .identity { padding: 18px; min-height: 0; }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# 5. HEADER
# =========================================================
left_panel, right_panel = st.columns([0.82, 1.7], gap="large")

with left_panel:
    st.markdown(
        '<div class="brand">NOFACE</div>'
        '<div class="subtitle">SAY WITHOUT BEING SEEN.</div>'
        '<div style
