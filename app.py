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
    page_title="EcoSort AI — Klasifikasi Sampah CNN",
    page_icon="♻️",
    layout="centered"
)

# Custom CSS agar tampilan rapi di HP maupun Laptop
st.markdown("""
    <style>
    .main-title {
        text-align: center;
        font-size: 2.1rem;
        font-weight: 800;
        color: #10b981;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        text-align: center;
        color: #94a3b8;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    .result-card-organik {
        background-color: rgba(34, 197, 94, 0.15);
        border: 2px solid #22c55e;
        border-radius: 14px;
        padding: 18px;
        margin-top: 12px;
    }
    .result-card-anorganik {
        background-color: rgba(245, 158, 11, 0.15);
        border: 2px solid #f59e0b;
        border-radius: 14px;
        padding: 18px;
        margin-top: 12px;
    }
    </style>
""", unsafe_allow_html=True)

def extract_gdrive_id(url: str):
    match = re.search(r'(?:/d/|id=)([a-zA-Z0-9_-]{20,})', url.strip())
    return match.group(1) if match else None

def download_model_from_gdrive(url: str, output_path: str):
    file_id = extract_gdrive_id(url)
    if not file_id:
        raise ValueError("Link Google Drive tidak valid. Pastikan memakai link berbagi file (/d/...).")

    # Metode 1: Unduh via gdown memakai parameter id= (menghindari bug TypeError pada fuzzy=True)
    try:
        gdown.download(id=file_id, output=output_path, quiet=False)
    except Exception:
        pass

    if os.path.exists(output_path) and os.path.getsize(output_path) > 1_000_000:
        return

    # Metode 2 (Fallback): Unduh langsung dari endpoint file besar Google Drive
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

# Unduh model dari Google Drive jika belum tersimpan di server Streamlit
MODEL_PATH = 'model_sampah_cnn.h5'
if not os.path.exists(MODEL_PATH) or os.path.getsize(MODEL_PATH) < 1_000_000:
    if "drive.google.com" not in GDRIVE_URL:
        st.error("⚠️ Link Google Drive model belum dimasukkan ke variabel GDRIVE_URL di dalam file app.py!")
        st.stop()
    with st.spinner("Mengunduh model CNN dari Google Drive (~108 MB, hanya sekali saat server aktif)..."):
        try:
            download_model_from_gdrive(GDRIVE_URL, MODEL_PATH)
        except Exception as e:
            st.error(f"Gagal memuat model dari Google Drive: {e}")
            st.stop()

# Load model dengan cache agar cepat dan hemat RAM server
@st.cache_resource
def load_cnn_model():
    return tf.keras.models.load_model(MODEL_PATH, compile=False)

model = load_cnn_model()

# Header Aplikasi
st.markdown('<div class="main-title">♻️ EcoSort AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Klasifikasi Citra Sampah Organik & Anorganik Berbasis 2D CNN • Kelompok 6</div>', unsafe_allow_html=True)

# Pilihan Input: Upload dari HP/PC atau Jepret Kamera Langsung
tab1, tab2 = st.tabs(["📁 Upload / Pilih dari HP", "📸 Jepret Kamera Langsung"])

image_file = None
with tab1:
    uploaded = st.file_uploader(
        "Pilih foto sampah (JPG, JPEG, PNG) — di HP bisa langsung pilih Kamera",
        type=["jpg", "jpeg", "png"]
    )
    if uploaded is not None:
        image_file = uploaded

with tab2:
    camera_photo = st.camera_input("Arahkan kamera ke objek sampah lalu ambil foto")
    if camera_photo is not None:
        image_file = camera_photo

# Proses Prediksi
if image_file is not None:
    img = Image.open(image_file).convert("RGB")
    st.image(img, caption="Citra Sampah yang Dianalisis", use_container_width=True)

    with st.spinner("Model CNN sedang menganalisis tekstur & bentuk sampah..."):
        img_resized = img.resize((150, 150))
        x = np.array(img_resized, dtype=np.float32)
        x = np.expand_dims(x, axis=0)
        x = x / 255.0

        # Prediksi (Urutan abjad folder: 0 = Anorganik, 1 = Organik)
        preds = model.predict(x)[0]
        prob_anorganik = float(preds[0]) * 100
        prob_organik = float(preds[1]) * 100

    st.subheader("📊 Hasil Klasifikasi Model")

    if prob_organik > prob_anorganik:
        st.markdown(f"""
            <div class="result-card-organik">
                <h3 style="color:#22c55e; margin:0;">🌿 SAMPAH ORGANIK (Biodegradable)</h3>
                <p style="margin:6px 0 0 0; font-size:1rem;">Tingkat Keyakinan (Confidence): <b>{prob_organik:.2f}%</b></p>
                <hr style="border-color: rgba(34,197,94,0.3); margin:10px 0;">
                <p style="margin:0; font-size:0.9rem;"><b>💡 Rekomendasi Penanganan:</b> Masukkan ke tempat sampah <b>Hijau (Organik)</b>. Sampah ini mudah terurai alami oleh mikroorganisme dan dapat diolah menjadi pupuk kompos atau pakan maggot BSF.</p>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="result-card-anorganik">
                <h3 style="color:#f59e0b; margin:0;">♻️ SAMPAH ANORGANIK (Recyclable)</h3>
                <p style="margin:6px 0 0 0; font-size:1rem;">Tingkat Keyakinan (Confidence): <b>{prob_anorganik:.2f}%</b></p>
                <hr style="border-color: rgba(245,158,11,0.3); margin:10px 0;">
                <p style="margin:0; font-size:0.9rem;"><b>💡 Rekomendasi Penanganan:</b> Masukkan ke tempat sampah <b>Kuning (Anorganik)</b>. Bersihkan jika perlu dan salurkan ke Bank Sampah untuk proses daur ulang (3R).</p>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write(f"**🌿 Probabilitas Organik:** `{prob_organik:.2f}%`")
    st.progress(int(round(prob_organik)))

    st.write(f"**♻️ Probabilitas Anorganik:** `{prob_anorganik:.2f}%`")
    st.progress(int(round(prob_anorganik)))

st.divider()
with st.expander("ℹ️ Informasi Arsitektur Model & Tim Pengembang"):
    st.markdown("""
    - **Tim Pengembang:** Kelompok 6 (Ilham Kamal & Aldino)
    - **Arsitektur:** 2D Convolutional Neural Network (3 blok Conv2D + MaxPooling2D, Dense 512, Dropout 0.5, Output Softmax 2 Kelas)
    - **Input Citra:** `150 × 150` piksel RGB dengan normalisasi `1/255`
    - **Skema Dataset:** 600 citra (70% data latih publik Kaggle & 30% data uji privat kamera smartphone)
    """)
