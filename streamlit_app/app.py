from pathlib import Path
import numpy as np
from PIL import Image
import streamlit as st
import tensorflow as tf #type:ignore
from tensorflow.keras.applications.resnet50 import preprocess_input

MODEL_PATH = Path(__file__).resolve().parents[1] / "backend" / "best_resnet50.keras"

st.set_page_config(page_title="PokeScanner", page_icon="🃏", layout="centered")

@st.cache_resource
def load_pokecheck_model():
    return tf.keras.models.load_model(MODEL_PATH)

def predict_card(pil_img: Image.Image, model):
    img = pil_img.convert("RGB").resize((224, 224))
    arr = np.array(img, dtype=np.float32)
    # Jika saat training pakai rescale=1./255, ganti baris di bawah menjadi: arr = arr / 255.0
    arr = preprocess_input(arr)
    batch = np.expand_dims(arr, axis=0)

    pred = model.predict(batch, verbose=0)
    prob_real = float(pred[0][0])
    if prob_real >= 0.5:
        return "REAL", prob_real * 100.0, prob_real
    return "FAKE", (1.0 - prob_real) * 100.0, prob_real

st.title("PokeScanner — AI Pokémon Card Authenticator")
st.caption("ResNet50 · Batch Upload & Camera Scanner")

if not MODEL_PATH.exists():
    st.error(f"Model tidak ditemukan di: {MODEL_PATH}")
    st.stop()

with st.spinner("Memuat model ResNet50..."):
    model = load_pokecheck_model()

tab_upload, tab_cam = st.tabs(["Batch Upload Image", "Use Camera Scanner"])

with tab_upload:
    uploaded_files = st.file_uploader(
        "Pilih foto kartu Pokémon",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
    )
    if uploaded_files:
        for file in uploaded_files:
            img = Image.open(file)
            label, conf, raw = predict_card(img, model)
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(img, use_container_width=True)
            with col2:
                st.subheader(file.name)
                if label == "REAL":
                    st.success(f"**REAL** — Confidence: **{conf:.2f}%** (`raw={raw:.4f}`)")
                else:
                    st.error(f"**FAKE** — Confidence: **{conf:.2f}%** (`raw={raw:.4f}`)")

with tab_cam:
    cam_photo = st.camera_input("Arahkan kartu Pokémon ke kamera")
    if cam_photo:
        img = Image.open(cam_photo)
        label, conf, raw = predict_card(img, model)
        if label == "REAL":
            st.success(f"**REAL** — Confidence: **{conf:.2f}%** (`raw={raw:.4f}`)")
        else:
            st.error(f"**FAKE** — Confidence: **{conf:.2f}%** (`raw={raw:.4f}`)")