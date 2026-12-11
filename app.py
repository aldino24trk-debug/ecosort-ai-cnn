import os
import re
import requests
import gdown
import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image

# ==========================================
# TEMPEL LINK GOOGLE DRIVE FILE .h5 DI SINI
# ==========================================
GDRIVE_URL = "https://drive.google.com/file/d/1_nSPZvIHoc4Snytrcvoxe5J_hZbUHhF6/view?usp=sharing"

# Konfigurasi Halaman
st.set_page_config(
    page_title="EcoSort AI — EcoQuest Island | Waste Classifier",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def render_html(html_str: str):
    """Membersihkan indentasi agar Streamlit selalu merender HTML/SVG secara utuh."""
    cleaned = "\n".join(line.strip() for line in html_str.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

# ==========================================
# CUSTOM CSS: ECOSORT ISLAND 3D BLOCK THEME
# ==========================================
render_html("""
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
    :root {
        --ink: #29264f;
        --primary: #8065ed;
        --primary-dark: #453b7e;
        --organik: #37b982;
        --anorganik: #f2a847;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Nunito', sans-serif !important;
        color: #29264f;
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 8% 8%, rgba(255,190,104,0.22), transparent 24rem),
            radial-gradient(circle at 92% 18%, rgba(123,200,244,0.25), transparent 26rem),
            linear-gradient(180deg, #faf8ff 0%, #f1efff 52%, #f8f6ff 100%) !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1180px !important;
        padding-top: 1.2rem !important;
        padding-bottom: 3rem !important;
    }

    /* Floating Capsule Navbar */
    .eco-nav {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 20px;
        margin-bottom: 26px;
        border: 2px solid #e6e0ff;
        border-radius: 22px;
        background: rgba(255, 255, 255, 0.92);
        box-shadow: 0 7px 0 rgba(61, 51, 116, 0.08), 0 16px 35px rgba(65, 55, 126, 0.10);
    }
    .eco-brand {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .eco-brand-icon {
        width: 44px;
        height: 44px;
        border-radius: 14px;
        background: linear-gradient(145deg, #a18cff, #7356de);
        border: 2px solid #453c83;
        box-shadow: 0 4px 0 #453c83;
        color: #fff;
        font-size: 1.4rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .eco-brand-text {
        font-size: 1.15rem;
        font-weight: 900;
        line-height: 1.05;
        color: #29264f;
    }
    .eco-brand-text span { color: #8065ed; }
    .eco-brand-text small {
        display: block;
        margin-top: 4px;
        font-size: 0.56rem;
        letter-spacing: 1.8px;
        color: #8882ad;
        font-weight: 800;
    }
    .eco-nav-badge {
        padding: 10px 18px;
        border-radius: 13px;
        background: #ffbd5d;
        color: #45365e;
        border: 2px solid #463b67;
        box-shadow: 0 4px 0 #463b67;
        font-size: 0.78rem;
        font-weight: 900;
        text-decoration: none;
    }

    /* Hero Badges & Typography */
    .hero-tagline {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 13px;
        border-radius: 12px;
        background: #fff;
        border: 1px solid #e5defe;
        color: #7562c9;
        font-size: 0.68rem;
        font-weight: 900;
        letter-spacing: 1.1px;
        box-shadow: 0 4px 0 rgba(88, 73, 161, 0.08);
        margin-bottom: 12px;
    }
    .hero-level {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #7f7a9e;
        font-size: 0.68rem;
        font-weight: 900;
        letter-spacing: 1.6px;
        margin-bottom: 12px;
    }
    .hero-level b {
        background: #e9e3ff;
        color: #7155d2;
        padding: 4px 9px;
        border-radius: 7px;
        font-size: 0.6rem;
    }
    .level-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        background: #51c992;
        border-radius: 50%;
        box-shadow: 0 0 0 4px #dbf6e8;
    }
    .hero-title {
        color: #2e2b57;
        font-size: clamp(2.1rem, 4vw, 3.35rem);
        line-height: 1.04;
        letter-spacing: -1.5px;
        font-weight: 900;
        margin: 0 0 14px 0;
    }
    .hero-highlight {
        color: #8065ed;
        background: linear-gradient(transparent 62%, #ffd17d 62%);
        padding: 0 4px;
        border-radius: 6px;
    }
    .hero-desc {
        color: #696782;
        font-size: 0.98rem;
        line-height: 1.7;
        font-weight: 700;
        margin-bottom: 18px;
    }
    .eco-quest-tip {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 15px;
        border: 1px solid #e8e1ff;
        border-radius: 15px;
        background: #fff;
        box-shadow: 0 5px 0 rgba(83, 70, 147, 0.07);
        color: #77718e;
        font-size: 0.82rem;
        font-weight: 800;
    }
    .eco-quest-tip .tip-icon {
        width: 38px;
        height: 38px;
        border-radius: 12px;
        background: #fff0d6;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        border: 1px solid #ffe0a9;
        flex-shrink: 0;
