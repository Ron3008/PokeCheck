
from pathlib import Path
from io import BytesIO

import numpy as np
from PIL import Image
import streamlit as st
import tensorflow as tf  # type: ignore
from tensorflow.keras.applications.resnet50 import preprocess_input


# =========================
# CONFIGURATION
# =========================

MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "backend"
    / "best_resnet50.keras"
)

st.set_page_config(
    page_title="PokeScanner | Card Authenticator",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================
# CUSTOM CSS
# =========================

CSS_PATH = Path(__file__).parent / "style.css"

if CSS_PATH.exists():
    st.markdown(
        f"<style>{CSS_PATH.read_text()}</style>",
        unsafe_allow_html=True,
    )


# =========================
# MODEL
# =========================

@st.cache_resource
def load_pokecheck_model():
    return tf.keras.models.load_model(MODEL_PATH)


def predict_card(pil_img: Image.Image, model):
    img = pil_img.convert("RGB")

    arr = np.array(img, dtype=np.float32)

    arr = tf.image.resize_with_pad(
        arr,
        224,
        224,
    ).numpy()

    arr = preprocess_input(arr)

    batch = np.expand_dims(arr, axis=0)

    pred = model.predict(batch, verbose=0)

    prob_real = float(pred[0][0])

    if prob_real >= 0.5:
        return "REAL", prob_real * 100.0, prob_real

    return "FAKE", (1.0 - prob_real) * 100.0, prob_real


# =========================
# SESSION STATE
# =========================

if "upload_results" not in st.session_state:
    st.session_state.upload_results = []

if "upload_fingerprint" not in st.session_state:
    st.session_state.upload_fingerprint = None

if "camera_result" not in st.session_state:
    st.session_state.camera_result = None


# =========================
# HEADER
# =========================

st.markdown(
    """
    <div class="topbar">
        <div class="brand">
            <span class="brand-icon">🃏</span>
            <span>PokeScanner</span>
        </div>
        <div class="nav-label">AI CARD AUTHENTICATOR</div>
    </div>

    <div class="hero">
        <div class="hero-tag">POWERED BY RESNET50</div>
        <h1>Is Your Pokémon Card <span>Authentic?</span></h1>
        <p>
            Verify your Pokémon cards with AI-powered image classification.
            Upload your card or use your camera to get started.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================
# MODEL CHECK
# =========================

if not MODEL_PATH.exists():
    st.error(f"Model tidak ditemukan: {MODEL_PATH}")
    st.stop()

with st.spinner("Preparing PokeScanner..."):
    model = load_pokecheck_model()


# =========================
# SCANNER SECTION
# =========================

st.markdown(
    """
    <div class="section-heading">
        <h2>Card Scanner</h2>
        <p>Choose how you want to scan your Pokémon card.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_upload, tab_camera = st.tabs(
    ["📁  Batch Upload", "📷  Camera Scanner"]
)


# =========================
# BATCH UPLOAD
# =========================

with tab_upload:

    st.markdown(
        """
        <div class="upload-heading">
            <h3>Upload Your Cards</h3>
            <p>
                Select one or multiple card images.
                Supported formats: JPG, JPEG, PNG, WEBP.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_files = st.file_uploader(
        "Drop your card images here or browse files",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="batch_uploader",
    )

    if uploaded_files:

        fingerprint = tuple(
            (file.name, file.size)
            for file in uploaded_files
        )

        if fingerprint != st.session_state.upload_fingerprint:
            st.session_state.upload_results = []
            st.session_state.upload_fingerprint = fingerprint

        st.markdown(
            f"""
            <div class="preview-heading">
                <h3>Selected Cards</h3>
                <span>{len(uploaded_files)} image(s) selected</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Image previews
        preview_columns = st.columns(4)

        for index, file in enumerate(uploaded_files):
            img = Image.open(BytesIO(file.getvalue())).convert("RGB")

            with preview_columns[index % 4]:
                st.image(
                    img,
                    use_container_width=True,
                )
                st.caption(file.name)

        st.markdown("<div class='analyze-wrapper'></div>", unsafe_allow_html=True)

        if st.button(
            "Analyze Cards →",
            type="primary",
            use_container_width=True,
            key="analyze_batch",
        ):

            results = []

            progress = st.progress(0)
            status = st.empty()

            for index, file in enumerate(uploaded_files):

                status.caption(
                    f"Analyzing {file.name} ({index + 1}/{len(uploaded_files)})"
                )

                img = Image.open(
                    BytesIO(file.getvalue())
                ).convert("RGB")

                label, confidence, raw = predict_card(img, model)

                results.append({
                    "name": file.name,
                    "image": img.copy(),
                    "label": label,
                    "confidence": confidence,
                    "raw": raw,
                })

                progress.progress(
                    (index + 1) / len(uploaded_files)
                )

            st.session_state.upload_results = results

            status.empty()
            progress.empty()

            st.success("Analysis completed!")

        # Display results
        if st.session_state.upload_results:

            results = st.session_state.upload_results

            st.markdown(
                """
                <div class="results-heading">
                    <h3>Analysis Results</h3>
                    <p>Here is the authenticity analysis for your cards.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            real_count = sum(
                result["label"] == "REAL"
                for result in results
            )

            fake_count = sum(
                result["label"] == "FAKE"
                for result in results
            )

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric("Total Cards", len(results))
            metric2.metric("Authentic", real_count)
            metric3.metric("Fake", fake_count)

            for result in results:

                with st.container(border=True):

                    image_col, detail_col = st.columns([1, 3])

                    with image_col:
                        st.image(
                            result["image"],
                            use_container_width=True,
                        )

                    with detail_col:

                        st.markdown(
                            f"**{result['name']}**"
                        )

                        if result["label"] == "REAL":
                            st.success(
                                f"AUTHENTIC · {result['confidence']:.2f}% confidence"
                            )
                        else:
                            st.error(
                                f"FAKE · {result['confidence']:.2f}% confidence"
                            )

                        st.caption(
                            f"Model output: {result['raw']:.4f}"
                        )

    else:
        st.session_state.upload_results = []
        st.session_state.upload_fingerprint = None

        st.info(
            "Upload one or more Pokémon card images to get started."
        )


# =========================
# CAMERA SCANNER
# =========================

with tab_camera:

    st.markdown(
        """
        <div class="upload-heading">
            <h3>Scan Your Card</h3>
            <p>
                Use your device camera to capture a Pokémon card.
                Make sure the card is clearly visible.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cam_photo = st.camera_input(
        "Capture your Pokémon card",
        key="camera_capture",
    )

    if cam_photo:

        img = Image.open(cam_photo).convert("RGB")

        st.markdown("#### Captured Image")

        st.image(
            img,
            use_container_width=False,
            width=320,
        )

        if st.button(
            "Analyze Captured Card →",
            type="primary",
            use_container_width=True,
            key="analyze_camera",
        ):

            with st.spinner("Analyzing your card..."):

                label, confidence, raw = predict_card(
                    img,
                    model,
                )

                st.session_state.camera_result = {
                    "label": label,
                    "confidence": confidence,
                    "raw": raw,
                }

        if st.session_state.camera_result:

            result = st.session_state.camera_result

            if result["label"] == "REAL":
                st.success(
                    f"AUTHENTIC · {result['confidence']:.2f}% confidence"
                )
            else:
                st.error(
                    f"FAKE · {result['confidence']:.2f}% confidence"
                )

            st.caption(
                f"Model output: {result['raw']:.4f}"
            )


# =========================
# FOOTER
# =========================

st.markdown(
    """
    <div class="footer">
        <div class="footer-brand">PokeScanner</div>
        <p>
            AI-powered Pokémon card authenticity classification.
        </p>
        <span>Powered by ResNet50 · Academic Project</span>
    </div>
    """,
    unsafe_allow_html=True,
)
