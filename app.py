import os
import re
import requests
import gdown
import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image, ImageOps

# ==========================================
# TEMPEL LINK GOOGLE DRIVE FILE model_sampah_pro_mobilenet.h5 DI SINI
# ==========================================
GDRIVE_URL = "https://drive.google.com/file/d/1Vn-hmOrla9Jezf2QcrqqJzFhTXmVejOG/view?usp=sharing"

st.set_page_config(
    page_title="EcoSort AI Pro — Waste Classifier & Dataset Curator",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def render_html(html_str: str):
    cleaned = "\n".join(line.strip() for line in html_str.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

# ==========================================
# CUSTOM CSS: ECOSORT ISLAND 3D BLOCK THEME
# ==========================================
render_html("""
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&display=swap" rel="stylesheet">
<style>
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
    [data-testid="stHeader"] { background: transparent !important; }
    .block-container {
        max-width: 1180px !important;
        padding-top: 1.2rem !important;
        padding-bottom: 3rem !important;
    }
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
    .eco-brand { display: flex; align-items: center; gap: 12px; }
    .eco-brand-icon {
        width: 44px; height: 44px; border-radius: 14px;
        background: linear-gradient(145deg, #a18cff, #7356de);
        border: 2px solid #453c83; box-shadow: 0 4px 0 #453c83;
        color: #fff; font-size: 1.4rem;
        display: flex; align-items: center; justify-content: center;
    }
    .eco-brand-text { font-size: 1.15rem; font-weight: 900; line-height: 1.05; color: #29264f; }
    .eco-brand-text span { color: #8065ed; }
    .eco-brand-text small {
        display: block; margin-top: 4px; font-size: 0.56rem;
        letter-spacing: 1.8px; color: #8882ad; font-weight: 800;
    }
    .eco-nav-badge {
        padding: 10px 18px; border-radius: 13px; background: #ffbd5d;
        color: #45365e; border: 2px solid #463b67; box-shadow: 0 4px 0 #463b67;
        font-size: 0.78rem; font-weight: 900; text-decoration: none;
    }
    .sec-tag {
        display: inline-block; border-radius: 9px; background: #e9e4ff;
        color: #7155d2; font-size: 0.68rem; font-weight: 900;
        letter-spacing: 1px; padding: 6px 12px; text-transform: uppercase; margin-bottom: 8px;
    }
    .sec-title {
        color: #302c58; font-size: clamp(1.6rem, 2.8vw, 2.2rem);
        font-weight: 900; letter-spacing: -0.7px; margin: 0 0 6px 0;
    }
    .sec-sub { color: #77748f; font-weight: 700; font-size: 0.95rem; margin-bottom: 18px; }
    .game-card {
        background: #ffffff; border: 1px solid #e4def9; border-radius: 22px;
        padding: 22px; box-shadow: 0 8px 0 rgba(78, 64, 145, 0.08), 0 16px 35px rgba(79, 68, 139, 0.07);
        margin-bottom: 16px;
    }
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p,
    [data-testid="stFileUploader"] label, [data-testid="stFileUploader"] label p,
    [data-testid="stCameraInput"] label, [data-testid="stCameraInput"] label p {
        color: #302c58 !important; font-weight: 800 !important; font-size: 0.92rem !important;
    }
    [data-testid="stFileUploaderDropzone"], [data-testid="stFileUploader"] section {
        background: linear-gradient(135deg, #f0edff, #e9f7ff) !important;
        border: 2px dashed #9c8be8 !important; border-radius: 18px !important;
        padding: 20px 22px !important; color: #4e4a73 !important;
    }
    [data-testid="stFileUploaderDropzoneInstructions"], [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] small, [data-testid="stFileUploaderDropzoneInstructions"] div,
    [data-testid="stFileUploaderFileName"], [data-testid="stFileUploaderFileData"] small, [data-testid="stImageCaption"] {
        color: #4e4a73 !important; font-weight: 700 !important;
    }
    [data-testid="stFileUploaderDropzone"] button, [data-testid="stFileUploader"] section button, [data-testid="stCameraInput"] button {
        background: linear-gradient(180deg, #9178fa, #7356df) !important;
        color: #ffffff !important; border: 2px solid #453b7e !important;
        border-radius: 12px !important; box-shadow: 0 4px 0 #453b7e !important;
        font-weight: 800 !important; padding: 8px 18px !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 10px !important; background: #f4f1ff !important;
        padding: 8px !important; border-radius: 16px !important; border: 1px solid #e4def9 !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] {
        background-color: #ebe6ff !important; color: #302c58 !important;
        border-radius: 12px !important; padding: 10px 18px !important; border: 1px solid #d5ccf7 !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] * {
        color: #302c58 !important; font-weight: 800 !important; font-size: 0.9rem !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] {
        background-color: #8065ed !important; border: 1px solid #453b7e !important; box-shadow: 0 3px 0 #453b7e !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] * {
        color: #ffffff !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"], div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
    }
    .empty-quest {
        background: #f6f4ff; border: 2px dashed #d2c9f5; border-radius: 18px;
        padding: 36px 20px; text-align: center; color: #77748f;
    }
    .verdict-organik {
        background: #e5f8ed; border: 2px solid #a9e7c1; border-radius: 18px;
        padding: 20px; box-shadow: 0 5px 0 rgba(55, 185, 130, 0.18); margin-bottom: 16px;
    }
    .verdict-anorganik {
        background: #fff4df; border: 2px solid #f7d59e; border-radius: 18px;
        padding: 20px; box-shadow: 0 5px 0 rgba(242, 168, 71, 0.22); margin-bottom: 16px;
    }
    .v-badge-org {
        display: inline-block; background: #c5efd5; color: #26794d;
        font-size: 0.72rem; font-weight: 900; padding: 4px 10px; border-radius: 7px; margin-bottom: 8px;
    }
    .v-badge-anorg {
        display: inline-block; background: #ffe5b7; color: #95601e;
        font-size: 0.72rem; font-weight: 900; padding: 4px 10px; border-radius: 7px; margin-bottom: 8px;
    }
    .prob-wrap { margin-bottom: 14px; }
    .prob-label {
        display: flex; justify-content: space-between; font-weight: 900;
        font-size: 0.88rem; color: #302c58; margin-bottom: 5px;
    }
    .prob-track {
        width: 100%; height: 15px; background: #eeeafa;
        border: 1px solid #d7d0ef; border-radius: 99px; overflow: hidden;
    }
    .prob-fill-org { height: 100%; background: linear-gradient(90deg, #37b982, #55c98c); border-radius: 99px; }
    .prob-fill-anorg { height: 100%; background: linear-gradient(90deg, #f2a847, #ffbd5d); border-radius: 99px; }
    .eco-footer {
        margin-top: 42px; background: #302c58; color: #e8e4ff;
        border-radius: 22px; padding: 24px; text-align: center; font-size: 0.88rem;
    }
</style>
""")

# ==========================================
# DOWNLOAD & LOAD MODEL PRO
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
    st.error("⚠️ Link Google Drive model belum dimasukkan ke variabel GDRIVE_URL!")
    st.stop()

FILE_ID = extract_gdrive_id(GDRIVE_URL)
MODEL_PATH = f"model_pro_{FILE_ID}.h5"

if not os.path.exists(MODEL_PATH) or os.path.getsize(MODEL_PATH) < 1_000_000:
    with st.spinner("Mengunduh model Pro (MobileNetV2) dari Google Drive..."):
        try:
            download_model_from_gdrive(FILE_ID, MODEL_PATH)
        except Exception as e:
            st.error(f"Gagal memuat model: {e}")
            st.stop()

@st.cache_resource
def load_pro_model(path: str):
    return tf.keras.models.load_model(path, compile=False)

model = load_pro_model(MODEL_PATH)
model_size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)

# ==========================================
# PREPROCESSING PINTAR: AUTO CENTER-CROP + TTA
# ==========================================
def prepare_tta_batch(pil_img: Image.Image, target_size=(224, 224), focus_ratio=0.82):
    """
    1. Memperbaiki orientasi EXIF foto kamera HP.
    2. Memotong bagian tengah (center-crop) agar pinggiran meja/lantai terbuang.
    3. Membuat 4 variasi (original, flip horizontal, zoom tengah, rotate ringan) untuk Test-Time Augmentation.
    """
    img = ImageOps.exif_transpose(pil_img).convert("RGB")
    w, h = img.size
    side = int(min(w, h) * focus_ratio)
    left = (w - side) // 2
    top = (h - side) // 2
    cropped_main = img.crop((left, top, left + side, top + side))

    # Zoom lebih rapat untuk menangkap detail tekstur objek tunggal
    tight_side = int(min(w, h) * 0.68)
    t_left = (w - tight_side) // 2
    t_top = (h - tight_side) // 2
    cropped_tight = img.crop((t_left, t_top, t_left + tight_side, t_top + tight_side))

    views = [
        cropped_main.resize(target_size, Image.Resampling.LANCZOS),
        ImageOps.mirror(cropped_main).resize(target_size, Image.Resampling.LANCZOS),
        cropped_tight.resize(target_size, Image.Resampling.LANCZOS),
        cropped_main.rotate(12, resample=Image.Resampling.BICUBIC).resize(target_size, Image.Resampling.LANCZOS),
    ]

    batch = np.stack([np.array(v, dtype=np.float32) for v in views], axis=0)
    # Normalisasi MobileNetV2: rentang [-1, 1]
    batch = (batch / 127.5) - 1.0
    return batch, cropped_main

# ==========================================
# UI WORKSPACE
# ==========================================
render_html("""
<div class="eco-nav">
    <div class="eco-brand">
        <div class="eco-brand-icon">♻</div>
        <div class="eco-brand-text">EcoSort <span>AI PRO</span><small>MOBILENETV2 + TTA • DATASET CURATOR</small></div>
    </div>
    <a href="#play-scan" class="eco-nav-badge">SCAN OBJECT ↗</a>
</div>
""")

render_html("""
<div id="play-scan">
    <span class="sec-tag">High-Precision Single Object Inference</span>
    <h2 class="sec-title">Waste Image Classification &amp; Private Dataset Validator</h2>
    <p class="sec-sub">Dilengkapi Auto Center-Crop (membuang pinggiran meja/lantai) dan 4-View Test-Time Augmentation (TTA).</p>
</div>
""")

col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    render_html("""
    <div class="game-card" style="margin-bottom:12px;">
        <div style="font-size:1.1rem; font-weight:900; color:#302c58;">1. Upload or Snap Single Object</div>
        <div style="font-size:0.83rem; color:#817d9b; font-weight:700;">Posisikan objek sampah di bagian tengah bingkai kamera.</div>
    </div>
    """)

    focus_pct = st.slider(
        "Area Fokus Tengah (Center-Crop % — perkecil jika background di pinggir ramai)",
        min_value=60, max_value=100, value=82, step=2
    )

    tab1, tab2 = st.tabs(["📁 Upload / Galeri HP", "📸 Jepret Kamera Langsung"])
    image_file = None

    with tab1:
        uploaded = st.file_uploader("Pilih foto sampah (JPG, JPEG, PNG)", type=["jpg", "jpeg", "png"])
        if uploaded is not None:
            image_file = uploaded

    with tab2:
        camera_photo = st.camera_input("Arahkan kamera ke objek tunggal di tengah layar")
        if camera_photo is not None:
            image_file = camera_photo

with col_right:
    render_html("""
    <div class="game-card" style="margin-bottom:12px;">
        <div style="font-size:1.1rem; font-weight:900; color:#302c58;">2. Analysis Results (4-View TTA Average)</div>
        <div style="font-size:0.83rem; color:#817d9b; font-weight:700;">Rata-rata prediksi dari 4 sudut crop &amp; pantulan untuk mencegah miss.</div>
    </div>
    """)

    if image_file is None:
        render_html("""
        <div class="empty-quest">
            <div style="font-size:2.8rem; margin-bottom:10px;">🎯</div>
            <strong style="color:#302c58; font-size:1.05rem; display:block; margin-bottom:6px;">Siap Memvalidasi Objek Tunggal</strong>
            <p style="font-size:0.88rem; margin:0;">Unggah atau jepret foto sampah di sebelah kiri untuk menguji akurasi model Pro.</p>
        </div>
        """)
    else:
        raw_img = Image.open(image_file)
        batch_x, focused_preview = prepare_tta_batch(raw_img, target_size=(224, 224), focus_ratio=focus_pct / 100.0)

        st.image(focused_preview, caption="Area Fokus Tengah yang Dianalisis Model", use_container_width=True)

        with st.spinner("Menjalankan inferensi 4-View TTA..."):
            # Urutan folder Kaggle TRAIN: {'O': 0 (Organik), 'R': 1 (Anorganik)}
            preds_batch = model.predict(batch_x, verbose=0)
            mean_preds = np.mean(preds_batch, axis=0)
            prob_organik = float(mean_preds[0]) * 100
            prob_anorganik = float(mean_preds[1]) * 100

        if prob_organik > prob_anorganik:
            render_html(f"""
            <div class="verdict-organik">
                <span class="v-badge-org">CLASS O • BIODEGRADABLE • TTA VERIFIED</span>
                <div style="font-size:1.45rem; font-weight:900; color:#278453; margin-bottom:4px;">🌿 SAMPAH ORGANIK</div>
                <div style="font-size:0.92rem; color:#26794d; font-weight:800;">TTA Confidence: <b>{prob_organik:.2f}%</b></div>
                <hr style="border:none; border-top:1px dashed rgba(48,44,88,0.2); margin:12px 0;">
                <div style="font-size:0.86rem; color:#3b5246; font-weight:700;">
                    <b>💡 Rekomendasi:</b> Cocok dimasukkan ke folder <b>Dataset Private → Organik</b> (Tempat sampah Hijau / Kompos).
                </div>
            </div>
            """)
        else:
            render_html(f"""
            <div class="verdict-anorganik">
                <span class="v-badge-anorg">CLASS R • RECYCLABLE • TTA VERIFIED</span>
                <div style="font-size:1.45rem; font-weight:900; color:#ae741f; margin-bottom:4px;">♻️ SAMPAH ANORGANIK</div>
                <div style="font-size:0.92rem; color:#95601e; font-weight:800;">TTA Confidence: <b>{prob_anorganik:.2f}%</b></div>
                <hr style="border:none; border-top:1px dashed rgba(48,44,88,0.2); margin:12px 0;">
                <div style="font-size:0.86rem; color:#5c4b32; font-weight:700;">
                    <b>💡 Rekomendasi:</b> Cocok dimasukkan ke folder <b>Dataset Private → Anorganik</b> (Tempat sampah Kuning / Daur Ulang 3R).
                </div>
            </div>
            """)

        render_html(f"""
        <div class="game-card">
            <div class="prob-wrap">
                <div class="prob-label">
                    <span>🌿 Organic Waste (O)</span>
                    <span>{prob_organik:.2f}%</span>
                </div>
                <div class="prob-track"><div class="prob-fill-org" style="width:{prob_organik:.2f}%;"></div></div>
            </div>
            <div class="prob-wrap" style="margin-bottom:0;">
                <div class="prob-label">
                    <span>♻️ Inorganic Waste (R)</span>
                    <span>{prob_anorganik:.2f}%</span>
                </div>
                <div class="prob-track"><div class="prob-fill-anorg" style="width:{prob_anorganik:.2f}%;"></div></div>
            </div>
        </div>
        """)

render_html(f"""
<div class="eco-footer">
    <strong>EcoSort AI Pro — Group 6 (Ilham Kamal &amp; Aldino)</strong><br>
    MobileNetV2 Fine-Tuned + Auto Center-Crop &amp; 4-View TTA<br>
    <span style="font-size:0.76rem; color:#a59ed6;">Active Model ID: {FILE_ID[:10]}... ({model_size_mb:.1f} MB)</span>
</div>
""")
