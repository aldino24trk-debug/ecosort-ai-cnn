import os
import re
import requests
import gdown
import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image

# ==========================================
# TEMPEL LINK GOOGLE DRIVE FILE model_sampah_cnn_v2.h5 DI SINI
# ==========================================
GDRIVE_URL = "https://drive.google.com/file/d/1JyoJrw4vDS4zoPNwNwLzMO-lq4PT6bbY/view?usp=sharing"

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
    }

    /* Island Scene Card */
    .island-scene {
        position: relative;
        overflow: hidden;
        border-radius: 30px;
        background: linear-gradient(145deg, #e3ddff 0%, #d5eff9 56%, #eaf9e8 100%);
        border: 2px solid #ffffff;
        box-shadow: 0 12px 0 rgba(75, 63, 137, 0.10), 0 20px 40px rgba(87, 76, 146, 0.13);
        padding: 14px;
    }
    .scene-topline {
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #625b92;
        font-size: 0.65rem;
        font-weight: 900;
        letter-spacing: 1.1px;
        margin-bottom: 4px;
    }
    .scene-topline b {
        padding: 6px 10px;
        border-radius: 9px;
        background: rgba(255, 255, 255, 0.8);
        border: 1px solid rgba(114, 99, 177, 0.16);
    }
    .scene-xp-badge {
        display: inline-block;
        padding: 6px 11px;
        border-radius: 10px;
        background: #ffca6f;
        border: 2px solid #6a4c65;
        color: #5c4264;
        box-shadow: 0 3px 0 #6a4c65;
        font-size: 0.65rem;
        font-weight: 900;
    }

    /* Hero Facts Strip */
    .hero-facts {
        margin-top: 24px;
        margin-bottom: 34px;
        display: grid;
        grid-template-columns: 1.3fr 1fr 1fr 1fr;
        gap: 12px;
        padding: 16px 20px;
        border: 1px solid #e5dfff;
        border-radius: 20px;
        background: rgba(255, 255, 255, 0.9);
        box-shadow: 0 7px 0 rgba(76, 63, 143, 0.06);
        align-items: center;
    }
    @media (max-width: 768px) {
        .hero-facts { grid-template-columns: 1fr 1fr; }
    }
    .fact-lead {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .fact-icon {
        width: 40px;
        height: 40px;
        display: grid;
        place-items: center;
        border-radius: 13px;
        background: #f1edff;
        font-size: 1.2rem;
    }
    .fact-item b {
        display: block;
        color: #302c58;
        font-size: 1.15rem;
        font-weight: 900;
    }
    .fact-item span {
        color: #8984a1;
        font-size: 0.72rem;
        font-weight: 800;
    }

    /* Section Header */
    .sec-tag {
        display: inline-block;
        border-radius: 9px;
        background: #e9e4ff;
        color: #7155d2;
        font-size: 0.68rem;
        font-weight: 900;
        letter-spacing: 1px;
        padding: 6px 12px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .sec-title {
        color: #302c58;
        font-size: clamp(1.6rem, 2.8vw, 2.2rem);
        font-weight: 900;
        letter-spacing: -0.7px;
        margin: 0 0 6px 0;
    }
    .sec-sub {
        color: #77748f;
        font-weight: 700;
        font-size: 0.95rem;
        margin-bottom: 18px;
    }

    /* Game Cards */
    .game-card {
        background: #ffffff;
        border: 1px solid #e4def9;
        border-radius: 22px;
        padding: 22px;
        box-shadow: 0 8px 0 rgba(78, 64, 145, 0.08), 0 16px 35px rgba(79, 68, 139, 0.07);
        margin-bottom: 16px;
    }

    /* Styling Streamlit Widgets inside Workspace */
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] label p,
    [data-testid="stCameraInput"] label,
    [data-testid="stCameraInput"] label p {
        color: #302c58 !important;
        font-weight: 800 !important;
        font-size: 0.92rem !important;
    }

    [data-testid="stFileUploaderDropzone"],
    [data-testid="stFileUploader"] section {
        background: linear-gradient(135deg, #f0edff, #e9f7ff) !important;
        border: 2px dashed #9c8be8 !important;
        border-radius: 18px !important;
        padding: 20px 22px !important;
        color: #4e4a73 !important;
    }

    [data-testid="stFileUploaderDropzone"]:hover,
    [data-testid="stFileUploader"] section:hover {
        background: #e8e2ff !important;
        border-color: #7155d2 !important;
    }

    [data-testid="stFileUploaderDropzoneInstructions"],
    [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] small,
    [data-testid="stFileUploaderDropzoneInstructions"] div,
    [data-testid="stFileUploaderFileName"],
    [data-testid="stFileUploaderFileData"] small,
    [data-testid="stImageCaption"] {
        color: #4e4a73 !important;
        font-weight: 700 !important;
    }

    [data-testid="stFileUploaderDropzone"] button,
    [data-testid="stFileUploader"] section button,
    [data-testid="stCameraInput"] button {
        background: linear-gradient(180deg, #9178fa, #7356df) !important;
        color: #ffffff !important;
        border: 2px solid #453b7e !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 0 #453b7e !important;
        font-weight: 800 !important;
        padding: 8px 18px !important;
    }

    /* Fix Kontras Tab Aktif & Non-Aktif */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 10px !important;
        background: #f4f1ff !important;
        padding: 8px !important;
        border-radius: 16px !important;
        border: 1px solid #e4def9 !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] {
        background-color: #ebe6ff !important;
        color: #302c58 !important;
        border-radius: 12px !important;
        padding: 10px 18px !important;
        border: 1px solid #d5ccf7 !important;
        opacity: 1 !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] [data-testid="stMarkdownContainer"] p,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] span,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] div {
        color: #302c58 !important;
        opacity: 1 !important;
        font-weight: 800 !important;
        font-size: 0.9rem !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] {
        background-color: #8065ed !important;
        color: #ffffff !important;
        border: 1px solid #453b7e !important;
        box-shadow: 0 3px 0 #453b7e !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] [data-testid="stMarkdownContainer"] p,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] span,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] div {
        color: #ffffff !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
        background-color: transparent !important;
    }

    /* Empty & Verdict States */
    .empty-quest {
        background: #f6f4ff;
        border: 2px dashed #d2c9f5;
        border-radius: 18px;
        padding: 36px 20px;
        text-align: center;
        color: #77748f;
    }
    .verdict-organik {
        background: #e5f8ed;
        border: 2px solid #a9e7c1;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 5px 0 rgba(55, 185, 130, 0.18);
        margin-bottom: 16px;
    }
    .verdict-anorganik {
        background: #fff4df;
        border: 2px solid #f7d59e;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 5px 0 rgba(242, 168, 71, 0.22);
        margin-bottom: 16px;
    }
    .v-badge-org {
        display: inline-block;
        background: #c5efd5;
        color: #26794d;
        font-size: 0.72rem;
        font-weight: 900;
        padding: 4px 10px;
        border-radius: 7px;
        margin-bottom: 8px;
    }
    .v-badge-anorg {
        display: inline-block;
        background: #ffe5b7;
        color: #95601e;
        font-size: 0.72rem;
        font-weight: 900;
        padding: 4px 10px;
        border-radius: 7px;
        margin-bottom: 8px;
    }

    /* Custom Probability Bars */
    .prob-wrap { margin-bottom: 14px; }
    .prob-label {
        display: flex;
        justify-content: space-between;
        font-weight: 900;
        font-size: 0.88rem;
        color: #302c58;
        margin-bottom: 5px;
    }
    .prob-track {
        width: 100%;
        height: 15px;
        background: #eeeafa;
        border: 1px solid #d7d0ef;
        border-radius: 99px;
        overflow: hidden;
    }
    .prob-fill-org {
        height: 100%;
        background: linear-gradient(90deg, #37b982, #55c98c);
        border-radius: 99px;
    }
    .prob-fill-anorg {
        height: 100%;
        background: linear-gradient(90deg, #f2a847, #ffbd5d);
        border-radius: 99px;
    }

    /* Education, Architecture & Team Cards */
    .edu-org {
        background: linear-gradient(160deg, #ffffff 55%, #effbf4);
        border: 1px solid #e4def9;
        border-top: 6px solid #55c98c;
        border-radius: 24px;
        padding: 24px;
        box-shadow: 0 8px 0 rgba(78, 64, 145, 0.08);
        height: 100%;
    }
    .edu-anorg {
        background: linear-gradient(160deg, #ffffff 55%, #fff7e9);
        border: 1px solid #e4def9;
        border-top: 6px solid #ffbd5d;
        border-radius: 24px;
        padding: 24px;
        box-shadow: 0 8px 0 rgba(78, 64, 145, 0.08);
        height: 100%;
    }
    .eco-chip {
        display: inline-block;
        background: #f2efff;
        color: #5c5684;
        border: 1px solid #e0daf8;
        border-radius: 9px;
        padding: 5px 10px;
        font-size: 0.8rem;
        font-weight: 800;
        margin: 3px 4px 3px 0;
    }
    .arch-box {
        background: #ffffff;
        border: 1px solid #e4def9;
        border-radius: 20px;
        padding: 22px;
        box-shadow: 0 8px 0 rgba(78, 64, 145, 0.08);
        height: 100%;
    }
    .team-tile {
        display: flex;
        align-items: center;
        gap: 16px;
        background: linear-gradient(150deg, #ffffff, #f5f1ff);
        border: 1px solid #e4def9;
        border-radius: 22px;
        padding: 22px;
        box-shadow: 0 8px 0 rgba(78, 64, 145, 0.08);
    }
    .team-avatar {
        width: 58px;
        height: 58px;
        border-radius: 18px;
        background: linear-gradient(145deg, #a58eff, #7156d8);
        border: 3px solid #453b7e;
        box-shadow: 0 5px 0 #453b7e;
        color: #fff;
        font-weight: 900;
        font-size: 1.25rem;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .eco-footer {
        margin-top: 42px;
        background: #302c58;
        color: #e8e4ff;
        border-radius: 22px;
        padding: 24px;
        text-align: center;
        font-size: 0.88rem;
    }
</style>
""")

# ==========================================
# FUNGSI DOWNLOAD & LOAD MODEL (OTOMATIS IKUTI FILE ID BARU)
# ==========================================
def extract_gdrive_id(url: str):
    match = re.search(r'(?:/d/|id=)([a-zA-Z0-9_-]{20,})', url.strip())
    return match.group(1) if match else None

def download_model_from_gdrive(file_id: str, output_path: str):
    try:
        gdown.download(id=file_id, output=output_path, quiet=False)
    except Exception:
        pass

    if os.path.exists(output_path) and os.path.getsize(output_path) > 1_000_000:
        return

    if os.path.exists(output_path):
        os.remove(output_path)

    direct_url = f"https://drive.usercontent.google.com/download?id={file_id}&export=download&confirm=t"
    with requests.get(direct_url, stream=True, timeout=180) as response:
        response.raise_for_status()
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

    if not os.path.exists(output_path) or os.path.getsize(output_path) < 1_000_000:
        raise RuntimeError("Gagal mengunduh model. Pastikan akses file Drive sudah 'Anyone with the link (Viewer)'.")

if "drive.google.com" not in GDRIVE_URL:
    st.error("⚠️ Link Google Drive model belum dimasukkan ke variabel GDRIVE_URL di dalam file app.py!")
    st.stop()

FILE_ID = extract_gdrive_id(GDRIVE_URL)
if not FILE_ID:
    st.error("⚠️ Format link Google Drive tidak valid. Pastikan memakai link berbagi file (/d/...).")
    st.stop()

# Nama file lokal unik berdasarkan FILE_ID sehingga tidak pernah bentrok dengan model lama
MODEL_PATH = f"model_sampah_{FILE_ID}.h5"

if not os.path.exists(MODEL_PATH) or os.path.getsize(MODEL_PATH) < 1_000_000:
    with st.spinner("Mengunduh model CNN V2 terbaru dari Google Drive (~11 MB)..."):
        try:
            download_model_from_gdrive(FILE_ID, MODEL_PATH)
        except Exception as e:
            st.error(f"Gagal memuat model dari Google Drive: {e}")
            st.stop()

@st.cache_resource
def load_cnn_model(path: str):
    return tf.keras.models.load_model(path, compile=False)

model = load_cnn_model(MODEL_PATH)
model_size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)

# ==========================================
# FLOATING CAPSULE NAVBAR
# ==========================================
render_html("""
<div class="eco-nav">
    <div class="eco-brand">
        <div class="eco-brand-icon">♻</div>
        <div class="eco-brand-text">EcoSort <span>AI</span><small>WASTE QUEST • KELOMPOK 6</small></div>
    </div>
    <a href="#play-scan" class="eco-nav-badge">PLAY &amp; SCAN ↗</a>
</div>
""")

# ==========================================
# HERO SECTION: ECOSORT ISLAND
# ==========================================
hero_col1, hero_col2 = st.columns([1.02, 1.08], gap="large")

with hero_col1:
    render_html("""
    <div class="hero-tagline">✦ A LITTLE GAME FOR A GREENER WORLD</div>
    <div class="hero-level"><span class="level-dot"></span> ECOSORT ISLAND <b>WORLD 02 • MODEL V2</b></div>
    <h1 class="hero-title">Make waste sorting your next <span class="hero-highlight">superpower.</span></h1>
    <p class="hero-desc">Step into EcoSort Island. Upload or snap a waste photo from your phone or PC, let our 4-Block 2D CNN identify it, and discover the right bin to build a cleaner world.</p>
    <div class="eco-quest-tip">
        <span class="tip-icon">👋</span>
        <span><strong style="color:#7155d2;">Eco says:</strong> “Ready, player? Upload atau jepret foto sampah di bawah untuk memulai quest!”</span>
    </div>
    """)

with hero_col2:
    render_html("""
    <div class="island-scene">
        <div class="scene-topline">
            <span>🟢 ECOSORT ISLAND</span>
            <span class="scene-xp-badge">✦ +100 ECO POINTS</span>
            <b>QUEST 02 / 03</b>
        </div>
        <svg viewBox="0 0 700 460" style="width:100%; height:auto; display:block;" shape-rendering="crispEdges">
            <ellipse cx="354" cy="405" rx="225" ry="24" fill="#6254a8" opacity="0.16"/>
            <g fill="#fff" opacity="0.88">
                <rect x="78" y="65" width="80" height="22"/><rect x="98" y="48" width="42" height="20"/><rect x="143" y="58" width="34" height="18"/>
                <rect x="510" y="98" width="88" height="21"/><rect x="532" y="80" width="42" height="20"/><rect x="579" y="90" width="34" height="18"/>
            </g>
            <g stroke="#4b4a78" stroke-width="5" stroke-linejoin="round">
                <polygon points="85,195 112,179 140,195 112,212" fill="#ffbf5a"/><polygon points="85,195 112,212 112,244 85,227" fill="#ec9442"/><polygon points="112,212 140,195 140,227 112,244" fill="#d97738"/>
                <polygon points="561,175 588,159 615,175 588,191" fill="#79d8ca"/><polygon points="561,175 588,191 588,223 561,207" fill="#52b9b2"/><polygon points="588,191 615,175 615,207 588,223" fill="#369c9c"/>
            </g>
            <polygon points="104,264 349,151 603,263 354,390" fill="#7b5d9d" stroke="#34345b" stroke-width="8" stroke-linejoin="round"/>
            <polygon points="104,264 354,390 351,427 104,304" fill="#8a5b49" stroke="#34345b" stroke-width="7" stroke-linejoin="round"/>
            <polygon points="354,390 603,263 603,303 351,427" fill="#674467" stroke="#34345b" stroke-width="7" stroke-linejoin="round"/>
            <polygon points="104,264 349,151 603,263 354,390" fill="#8bdc78" stroke="#34345b" stroke-width="8" stroke-linejoin="round"/>
            <polygon points="123,261 350,167 579,264 354,370" fill="#a6e987"/>
            <g stroke="#4c4a70" stroke-width="4" stroke-linejoin="round">
                <polygon points="273,299 315,279 350,296 308,317" fill="#f3d99c"/><polygon points="308,317 350,296 350,310 308,331" fill="#bd9a6d"/>
                <polygon points="333,325 375,304 410,321 368,342" fill="#f3d99c"/><polygon points="368,342 410,321 410,335 368,356" fill="#bd9a6d"/>
            </g>
            <g stroke="#4a4a70" stroke-width="5" stroke-linejoin="round">
                <rect x="169" y="188" width="22" height="65" fill="#9b694c"/>
                <rect x="142" y="151" width="75" height="49" fill="#43b96c"/><rect x="155" y="131" width="50" height="26" fill="#65d982"/>
                <rect x="501" y="211" width="19" height="50" fill="#9b694c"/>
                <rect x="479" y="177" width="65" height="43" fill="#43b96c"/><rect x="490" y="160" width="43" height="22" fill="#65d982"/>
            </g>
            <g stroke="#34345b" stroke-width="6" stroke-linejoin="round">
                <rect x="215" y="245" width="64" height="77" fill="#32bd83"/><rect x="207" y="231" width="80" height="18" fill="#198d6a"/>
                <rect x="231" y="264" width="32" height="36" fill="#d7ffed" stroke-width="3"/>
                <path d="M247 292 C229 278 237 262 251 259 C257 274 255 284 247 292 Z" fill="#43b96c" stroke="none"/>
            </g>
            <g stroke="#34345b" stroke-width="6" stroke-linejoin="round">
                <rect x="422" y="242" width="64" height="77" fill="#5c9ff0"/><rect x="414" y="228" width="80" height="18" fill="#3479cf"/>
                <rect x="438" y="262" width="32" height="37" fill="#e8f5ff" stroke-width="3"/>
                <path d="M454 269 L443 286 L451 286 L455 280 L460 286 L468 286 Z" fill="#3479cf" stroke="none"/>
            </g>
            <g stroke="#34345b" stroke-width="7" stroke-linejoin="round">
                <rect x="310" y="194" width="78" height="78" rx="5" fill="#ffbd62"/>
                <rect x="322" y="208" width="54" height="42" fill="#fff4db" stroke-width="4"/>
                <rect x="332" y="219" width="8" height="11" fill="#34345b" stroke="none"/><rect x="359" y="219" width="8" height="11" fill="#34345b" stroke="none"/>
                <path d="M339 238 Q350 249 362 238" fill="none" stroke="#34345b" stroke-width="4"/>
                <rect x="300" y="271" width="98" height="56" rx="4" fill="#8f7cf0"/>
                <rect x="275" y="281" width="25" height="17" fill="#ffbd62"/><rect x="398" y="281" width="25" height="17" fill="#ffbd62"/>
                <rect x="316" y="324" width="25" height="29" fill="#4d4a79"/><rect x="358" y="324" width="25" height="29" fill="#4d4a79"/>
            </g>
            <g fill="#fff" stroke="#34345b" stroke-width="4"><rect x="343" y="171" width="12" height="22"/><rect x="337" y="161" width="24" height="12" fill="#ffca55"/></g>
            <g fill="#ffbd62" stroke="#34345b" stroke-width="4"><path d="M300 151 L310 131 L320 151 L340 161 L320 171 L310 190 L300 171 L280 161 Z"/><path d="M538 297 L547 280 L556 297 L573 306 L556 315 L547 332 L538 315 L521 306 Z"/></g>
        </svg>
        <div style="display:flex; justify-content:space-between; font-size:0.68rem; font-weight:900; color:#625a87;">
            <span style="background:#fff; padding:5px 10px; border-radius:8px;">01 • ORGANIC BAY</span>
            <span style="background:#fff; padding:5px 10px; border-radius:8px;">02 • RECYCLING BAY</span>
        </div>
    </div>
    """)

# Facts Strip
render_html("""
<div class="hero-facts">
    <div class="fact-lead">
        <span class="fact-icon">🧩</span>
        <div>
            <b style="font-size:0.75rem; color:#7866c5; display:block;">YOUR QUEST V2</b>
            <small style="font-size:0.78rem; color:#817c9b; font-weight:800;">Learn. Scan. Sort.</small>
        </div>
    </div>
    <div class="fact-item"><b>4,000</b><span>Dataset images (V2)</span></div>
    <div class="fact-item"><b>85.75%</b><span>Validation accuracy</span></div>
    <div class="fact-item"><b>150 × 150</b><span>4-Block 2D CNN</span></div>
</div>
""")

# ==========================================
# LIVE CLASSIFIER WORKSPACE
# ==========================================
render_html("""
<div id="play-scan">
    <span class="sec-tag">Live Model Inference • V2</span>
    <h2 class="sec-title">Waste Image Classification Test</h2>
    <p class="sec-sub">Pilih atau jepret foto sampah langsung dari HP maupun PC untuk diklasifikasikan oleh model 4-Block 2D CNN kami.</p>
</div>
""")

col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    render_html("""
    <div class="game-card" style="margin-bottom:12px;">
        <div style="display:flex; align-items:center; gap:12px;">
            <div style="width:46px; height:46px; background:#f0ebff; border:1px solid #ddd4ff; border-radius:12px; padding:4px; flex-shrink:0;">
                <svg viewBox="0 0 80 80"><rect x="17" y="23" width="46" height="45" rx="12" fill="#8065ed"/><path d="M12 22 Q40 8 68 22 L64 29 Q40 20 16 29Z" fill="#ffbd5d"/><circle cx="31" cy="43" r="4" fill="#fff"/><circle cx="49" cy="43" r="4" fill="#fff"/><path d="M31 53 Q40 61 49 53" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M40 14V7" stroke="#8065ed" stroke-width="4" stroke-linecap="round"/><circle cx="40" cy="5" r="4" fill="#37b982"/></svg>
            </div>
            <div>
                <div style="font-size:1.1rem; font-weight:900; color:#302c58;">1. Upload or Snap Waste Image</div>
                <div style="font-size:0.83rem; color:#817d9b; font-weight:700;">Choose an item and let Eco scan it!</div>
            </div>
        </div>
    </div>
    """)

    tab1, tab2 = st.tabs(["📁 Upload / Galeri HP", "📸 Jepret Kamera Langsung"])
    image_file = None

    with tab1:
        uploaded = st.file_uploader(
            "Pilih foto sampah (JPG, JPEG, PNG) — di HP otomatis tersedia opsi Kamera",
            type=["jpg", "jpeg", "png"]
        )
        if uploaded is not None:
            image_file = uploaded

    with tab2:
        camera_photo = st.camera_input("Arahkan kamera ke objek sampah lalu ambil foto")
        if camera_photo is not None:
            image_file = camera_photo

with col_right:
    render_html("""
    <div class="game-card" style="margin-bottom:12px;">
        <div style="font-size:1.1rem; font-weight:900; color:#302c58;">2. Analysis Results &amp; Recommendations</div>
        <div style="font-size:0.83rem; color:#817d9b; font-weight:700;">Class prediction probabilities and waste management recommendations.</div>
    </div>
    """)

    if image_file is None:
        render_html("""
        <div class="empty-quest">
            <div style="font-size:2.8rem; margin-bottom:10px;">🌱</div>
            <strong style="color:#302c58; font-size:1.05rem; display:block; margin-bottom:6px;">Awaiting Input Image</strong>
            <p style="font-size:0.88rem; margin:0 0 10px 0;">Pilih foto sampah atau jepret kamera pada panel sebelah kiri untuk melihat hasil prediksi AI.</p>
            <span style="color:#6d57c8; font-size:0.8rem; font-weight:900;">🌿 Eco is waiting for your first image!</span>
        </div>
        """)
    else:
        img = Image.open(image_file).convert("RGB")
        st.image(img, caption="Citra Sampah yang Dianalisis", use_container_width=True)

        with st.spinner("Eco sedang menganalisis tekstur & bentuk sampah..."):
            img_resized = img.resize((150, 150))
            x = np.array(img_resized, dtype=np.float32)
            x = np.expand_dims(x, axis=0)
            x = x / 255.0

            # Sesuai output Colab train_generator.class_indices: {'Anorganik': 0, 'Organik': 1}
            preds = model.predict(x)[0]
            prob_anorganik = float(preds[0]) * 100
            prob_organik = float(preds[1]) * 100

        if prob_organik > prob_anorganik:
            render_html(f"""
            <div class="verdict-organik">
                <span class="v-badge-org">CLASS 1 • BIODEGRADABLE • +100 ECO POINTS</span>
                <div style="font-size:1.45rem; font-weight:900; color:#278453; margin-bottom:4px;">🌿 SAMPAH ORGANIK</div>
                <div style="font-size:0.92rem; color:#26794d; font-weight:800;">Model Confidence: <b>{prob_organik:.2f}%</b></div>
                <hr style="border:none; border-top:1px dashed rgba(48,44,88,0.2); margin:12px 0;">
                <div style="font-size:0.86rem; color:#3b5246; font-weight:700;">
                    <b>💡 Management Recommendation:</b> Masukkan ke tempat sampah <b>Hijau (Organik)</b>. Sampah ini terurai secara alami dan dapat diolah menjadi kompos atau pakan maggot BSF.
                </div>
            </div>
            """)
        else:
            render_html(f"""
            <div class="verdict-anorganik">
                <span class="v-badge-anorg">CLASS 0 • RECYCLABLE • +100 ECO POINTS</span>
                <div style="font-size:1.45rem; font-weight:900; color:#ae741f; margin-bottom:4px;">♻️ SAMPAH ANORGANIK</div>
                <div style="font-size:0.92rem; color:#95601e; font-weight:800;">Model Confidence: <b>{prob_anorganik:.2f}%</b></div>
                <hr style="border:none; border-top:1px dashed rgba(48,44,88,0.2); margin:12px 0;">
                <div style="font-size:0.86rem; color:#5c4b32; font-weight:700;">
                    <b>💡 Management Recommendation:</b> Masukkan ke tempat sampah <b>Kuning (Anorganik)</b>. Bersihkan jika perlu dan salurkan ke Bank Sampah untuk daur ulang (3R).
                </div>
            </div>
            """)

        render_html(f"""
        <div class="game-card">
            <div class="prob-wrap">
                <div class="prob-label">
                    <span>🌿 Organic Waste (Biodegradable)</span>
                    <span>{prob_organik:.2f}%</span>
                </div>
                <div class="prob-track"><div class="prob-fill-org" style="width:{prob_organik:.2f}%;"></div></div>
            </div>
            <div class="prob-wrap" style="margin-bottom:0;">
                <div class="prob-label">
                    <span>♻️ Inorganic Waste (Recyclable)</span>
                    <span>{prob_anorganik:.2f}%</span>
                </div>
                <div class="prob-track"><div class="prob-fill-anorg" style="width:{prob_anorganik:.2f}%;"></div></div>
            </div>
        </div>
        """)

# ==========================================
# EDUCATIONAL CONTENT SECTION
# ==========================================
render_html("""
<div style="margin-top: 38px;">
    <span class="sec-tag">Environmental Insights</span>
    <h2 class="sec-title">Understanding Organic &amp; Inorganic Waste</h2>
    <p class="sec-sub">Pemilahan sampah dari sumbernya adalah langkah penting untuk menekan pencemaran lingkungan dan memaksimalkan daur ulang.</p>
</div>
""")

edu1, edu2 = st.columns(2, gap="large")
with edu1:
    render_html("""
    <div class="edu-org">
        <div style="font-size:2rem; margin-bottom:10px;">🌿</div>
        <h3 style="color:#278453; font-size:1.35rem; font-weight:900; margin-bottom:8px;">Organic Waste</h3>
        <p style="color:#5d5b7d; font-size:0.9rem; font-weight:700; margin-bottom:14px;">Sampah yang berasal dari makhluk hidup/bahan biologis yang mudah diuraikan oleh mikroorganisme tanah tanpa mencemari ekosistem.</p>
        <div style="font-size:0.75rem; font-weight:900; color:#4e4a6d; margin-bottom:8px;">CONTOH SAMPAH ORGANIK:</div>
        <div style="margin-bottom:14px;">
            <span class="eco-chip">🍎 Kulit Buah &amp; Sayur</span>
            <span class="eco-chip">🍂 Daun Kering &amp; Ranting</span>
            <span class="eco-chip">🍚 Sisa Makanan</span>
            <span class="eco-chip">🥚 Cangkang Telur</span>
            <span class="eco-chip">☕ Ampas Kopi &amp; Teh</span>
        </div>
        <ul style="color:#55516f; font-size:0.86rem; font-weight:700; padding-left:18px; margin:0;">
            <li>Dapat diolah menjadi <b>kompos padat</b> maupun pupuk organik cair.</li>
            <li>Cocok untuk budidaya maggot Black Soldier Fly (BSF) guna mengurangi volume TPA.</li>
        </ul>
    </div>
    """)

with edu2:
    render_html("""
    <div class="edu-anorg">
        <div style="font-size:2rem; margin-bottom:10px;">♻️</div>
        <h3 style="color:#ae741f; font-size:1.35rem; font-weight:900; margin-bottom:8px;">Inorganic Waste</h3>
        <p style="color:#5d5b7d; font-size:0.9rem; font-weight:700; margin-bottom:14px;">Sampah dari bahan non-biologis, sintetis, atau olahan mineral yang sulit terurai secara alami dan dapat bertahan puluhan hingga ratusan tahun.</p>
        <div style="font-size:0.75rem; font-weight:900; color:#4e4a6d; margin-bottom:8px;">CONTOH SAMPAH ANORGANIK:</div>
        <div style="margin-bottom:14px;">
            <span class="eco-chip">🧴 Botol &amp; Kantong Plastik</span>
            <span class="eco-chip">🥫 Kaleng Logam &amp; Aluminium</span>
            <span class="eco-chip">🍾 Botol Kaca</span>
            <span class="eco-chip">📦 Kardus &amp; Kertas</span>
            <span class="eco-chip">🔋 Limbah Elektronik</span>
        </div>
        <ul style="color:#55516f; font-size:0.86rem; font-weight:700; padding-left:18px; margin:0;">
            <li>Dikelola melalui prinsip <b>3R (Reduce, Reuse, Recycle)</b> dan Bank Sampah.</li>
            <li>Plastik, logam, dan kaca dapat dilebur kembali menjadi bahan baku produk baru.</li>
        </ul>
    </div>
    """)

# ==========================================
# ARCHITECTURE & TEAM SECTION
# ==========================================
render_html("""
<div style="margin-top: 38px;">
    <span class="sec-tag">System Methodology</span>
    <h2 class="sec-title">Model Architecture &amp; Dataset Split</h2>
    <p class="sec-sub">Dibangun menggunakan 2D Convolutional Neural Network (CNN) dari nol untuk ekstraksi fitur citra otomatis.</p>
</div>
""")

a1, a2, a3 = st.columns(3, gap="medium")
with a1:
    render_html("""
    <div class="arch-box" style="border-bottom: 5px solid #8b75ee;">
        <div style="color:#8177bb; font-size:0.7rem; font-weight:900; margin-bottom:6px;">01 • DATASET V2 (4,000 IMAGES)</div>
        <h4 style="color:#302c58; font-weight:900; margin-bottom:8px;">70% Training &amp; 30% Testing</h4>
        <p style="color:#76728e; font-size:0.86rem; font-weight:700; margin:0;">Terdiri dari 2.000 Organik &amp; 2.000 Anorganik: 2.800 citra untuk <i>training</i> serta 1.200 citra untuk <i>testing</i> dengan akurasi validasi 85,75%.</p>
    </div>
    """)
with a2:
    render_html("""
    <div class="arch-box" style="border-bottom: 5px solid #5cbfe0;">
        <div style="color:#8177bb; font-size:0.7rem; font-weight:900; margin-bottom:6px;">02 • PREPROCESSING &amp; AUGMENTATION</div>
        <h4 style="color:#302c58; font-weight:900; margin-bottom:8px;">150×150 Resize &amp; Brightness Shift</h4>
        <p style="color:#76728e; font-size:0.86rem; font-weight:700; margin:0;">Setiap gambar input diseragamkan ke resolusi 150×150 piksel RGB, dinormalisasi [0, 1], serta diperkaya augmentasi rotasi, zoom, dan pencahayaan.</p>
    </div>
    """)
with a3:
    render_html("""
    <div class="arch-box" style="border-bottom: 5px solid #f2b454;">
        <div style="color:#8177bb; font-size:0.7rem; font-weight:900; margin-bottom:6px;">03 • 2D CNN ARCHITECTURE</div>
        <h4 style="color:#302c58; font-weight:900; margin-bottom:8px;">4 Conv2D Blocks + Softmax</h4>
        <p style="color:#76728e; font-size:0.86rem; font-weight:700; margin:0;">Menggunakan 4 lapisan konvolusi (16, 32, 64, 128 filter 3×3) + MaxPooling, Dense 256, Dropout 0.5, dan output Softmax 2 kelas.</p>
    </div>
    """)

render_html("""
<div style="margin-top: 38px;">
    <span class="sec-tag">Development Team</span>
    <h2 class="sec-title">Group 6</h2>
    <p class="sec-sub">Organic and Inorganic Waste Image Classification Using Convolutional Neural Network (CNN).</p>
</div>
""")

t1, t2 = st.columns(2, gap="large")
with t1:
    render_html("""
    <div class="team-tile">
        <div class="team-avatar">IK</div>
        <div>
            <h4 style="color:#302c58; font-weight:900; margin:0 0 4px 0;">Ilham Kamal</h4>
            <span style="color:#8065ed; font-size:0.84rem; font-weight:800;">Group 6 Member • Deep Learning &amp; Modeling</span>
        </div>
    </div>
    """)
with t2:
    render_html("""
    <div class="team-tile">
        <div class="team-avatar">AL</div>
        <div>
            <h4 style="color:#302c58; font-weight:900; margin:0 0 4px 0;">Aldino</h4>
            <span style="color:#8065ed; font-size:0.84rem; font-weight:800;">Group 6 Member • Dataset &amp; Web Integration</span>
        </div>
    </div>
    """)

render_html(f"""
<div class="eco-footer">
    <strong>EcoSort AI — Group 6 (Ilham Kamal &amp; Aldino)</strong><br>
    Organic and Inorganic Waste Image Classification Using Convolutional Neural Network (CNN)<br>
    <span style="font-size:0.76rem; color:#a59ed6;">Active Model ID: {FILE_ID[:10]}... ({model_size_mb:.1f} MB)</span>
</div>
""")
