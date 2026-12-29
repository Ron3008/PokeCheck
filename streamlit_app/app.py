
from pathlib import Path
from io import BytesIO
import base64

import numpy as np
from PIL import Image
import streamlit as st
import tensorflow as tf
from tensorflow.keras.applications.resnet50 import preprocess_input

from camera_component import camera_component


# =========================================
# CONFIGURATION
# =========================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR.parent / "backend" / "best_resnet50.keras"
CSS_PATH = BASE_DIR / "style.css"

st.set_page_config(
    page_title="PokéCheck | AI Card Authenticator",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================================
# CSS
# =========================================

if CSS_PATH.exists():
    st.markdown(
        f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )


# =========================================
# SESSION STATE
# =========================================

defaults = {
    "page": "home",
    "upload_key": 0,
    "batch_results": [],
    "batch_fingerprint": None,
    "camera_image": None,
    "camera_result": None,
    "camera_data_seen": None,
    "camera_key": 0,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================
# MODEL
# =========================================

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(MODEL_PATH)


def predict_card(image: Image.Image, model):
    image = image.convert("RGB")
    arr = np.array(image, dtype=np.float32)

    arr = tf.image.resize_with_pad(arr, 224, 224).numpy()
    arr = preprocess_input(arr)

    prediction = model.predict(
        np.expand_dims(arr, axis=0),
        verbose=0,
    )

    raw = float(prediction[0][0])

    if raw >= 0.5:
        return "REAL", raw * 100, raw

    return "FAKE", (1 - raw) * 100, raw


if not MODEL_PATH.exists():
    st.error(f"Model not found: {MODEL_PATH}")
    st.stop()

with st.spinner("Preparing PokéCheck..."):
    model = load_model()


# =========================================
# REUSABLE UI
# =========================================

def render_header():
    st.markdown(
        """
        <div class="site-header">
            <div class="header-pokeball">◉</div>
            <div class="header-title">PokéCheck</div>
            <div class="header-subtitle">
                AI Authenticator · ResNet50 Vision Classifier
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer():
    st.markdown(
        """
        <div class="site-footer">
            PokéCheck is a fan-made tool and is not affiliated with
            or endorsed by Nintendo or The Pokémon Company.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_example_card():
    st.markdown(
        """
        <div class="example-card">
            <div class="example-art">
                <div class="sample-label">SAMPLE</div>
                <div class="example-card-top">
                    <span>TRAINER</span>
                    <span>Supporter</span>
                </div>
                <div class="example-character">
                    Marnie
                </div>
                <div class="example-art-bottom">
                    POKÉMON CARD
                </div>
            </div>

            <div class="example-content">
                <h3>Example result you'll get</h3>

                <div class="example-result">
                    <span>Authentic Card</span>
                    <strong>97.7%</strong>
                </div>

                <p class="example-note">
                    Illustrative example only — your actual result
                    is computed by the ResNet50 model from the image
                    you upload.
                </p>

                <div class="inspection-title">
                    What the model inspects
                </div>

                <div class="inspection-item">
                    <span class="inspection-icon blue">◉</span>
                    Card texture, holo pattern and print quality
                </div>

                <div class="inspection-item">
                    <span class="inspection-icon blue">✓</span>
                    Font rendering and alignment of official prints
                </div>

                <div class="inspection-item">
                    <span class="inspection-icon red">✕</span>
                    Artifacts typical of counterfeit reprints
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero():
    left, right = st.columns(
        [1.4, 0.95],
        gap="large",
        vertical_alignment="center",
    )

    with left:
        st.markdown(
            """
            <div class="hero-tag">
                ✧ AI-powered authenticity check
            </div>

            <h1 class="hero-title">
                Detect Your Pokémon Cards
                <br>
                Authenticity Using AI
            </h1>

            <p class="hero-description">
                Not sure if that card is the real deal? Upload one or
                several card photos, or snap them with your camera —
                our ResNet50 vision model analyzes print texture,
                fonts and holo patterns to tell you whether each
                Pokémon card looks Authentic or Fake.
            </p>
            """,
            unsafe_allow_html=True,
        )

    with right:
        render_example_card()


def render_result_card(item):
    label = item["label"]

    if label == "REAL":
        status_class = "result-authentic"
        status_text = "Authentic Card"
        icon = "✓"
        confidence_color = "green"
    elif label == "FAKE":
        status_class = "result-fake"
        status_text = "Fake Card"
        icon = "✕"
        confidence_color = "red"
    else:
        status_class = "result-failed"
        status_text = "Could not analyze"
        icon = "⚠"
        confidence_color = "red"

    st.markdown(
        f"""
        <div class="result-status {status_class}">
            <div class="result-status-title">
                <span class="result-status-icon">{icon}</span>
                {status_text}
            </div>
            <div class="result-filename">
                {item["name"]} · {item.get("size", "")}
            </div>
            {
                f'<div class="result-confidence {confidence_color}">{item["confidence"]:.1f}%</div>'
                if label in ["REAL", "FAKE"]
                else '<div class="failed-message">Analysis failed — please check your connection and try again.</div>'
            }
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================
# HEADER
# =========================================

render_header()


# =========================================
# HOME PAGE
# =========================================

if st.session_state.page == "home":

    st.markdown('<div class="page-wrapper">', unsafe_allow_html=True)

    left, right = st.columns(
        [1.4, 0.95],
        gap="large",
        vertical_alignment="top",
    )

    with left:

        st.markdown(
            """
            <div class="hero-tag">
                ✧ AI-powered authenticity check
            </div>

            <h1 class="hero-title">
                Detect Your Pokémon Cards
                <br>
                Authenticity Using AI
            </h1>

            <p class="hero-description">
                Not sure if that card is the real deal? Upload one or
                several card photos, or snap them with your camera —
                our ResNet50 vision model analyzes print texture,
                fonts and holo patterns to tell you whether each
                Pokémon card looks Authentic or Fake.
            </p>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):

            uploaded_files = st.file_uploader(
                "Drag & drop your card image here",
                type=["jpg", "jpeg", "png", "webp"],
                accept_multiple_files=True,
                key=f"uploader_{st.session_state.upload_key}",
                label_visibility="visible",
            )

            if not uploaded_files:
                st.markdown(
                    """
                    <div class="upload-helper">
                        Select JPG, PNG or WEBP up to 10 MB.
                        <br>
                        Select several files to analyze a batch.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="selected-count">{len(uploaded_files)} cards queued</div>',
                    unsafe_allow_html=True,
                )

                preview_cols = st.columns(3)

                for i, file in enumerate(uploaded_files):
                    image = Image.open(
                        BytesIO(file.getvalue())
                    ).convert("RGB")

                    with preview_cols[i % 3]:
                        st.image(
                            image,
                            use_container_width=True,
                        )
                        st.caption(file.name)

            st.markdown("<div class='upload-actions'></div>", unsafe_allow_html=True)

            if uploaded_files:
                c1, c2, c3 = st.columns([1.2, 0.9, 0.8])

                with c1:
                    analyze = st.button(
                        f"✧ Analyze {len(uploaded_files)} Cards",
                        type="primary",
                        use_container_width=True,
                    )

                with c2:
                    if st.button("＋ Add More", use_container_width=True):
                        st.info(
                            "Select additional images using the upload area."
                        )

                with c3:
                    if st.button("Clear All", use_container_width=True):
                        st.session_state.upload_key += 1
                        st.session_state.batch_results = []
                        st.session_state.batch_fingerprint = None
                        st.rerun()

                if analyze:
                    results = []

                    st.session_state.page = "analyzing"

                    progress = st.progress(0)
                    status = st.empty()

                    for i, file in enumerate(uploaded_files):
                        image = Image.open(
                            BytesIO(file.getvalue())
                        ).convert("RGB")

                        status.markdown(
                            f"**Analyzing card {i + 1} of {len(uploaded_files)}...**"
                        )

                        try:
                            label, confidence, raw = predict_card(
                                image,
                                model,
                            )

                            result = {
                                "name": file.name,
                                "size": f"{file.size / 1024:.0f} KB",
                                "image": image.copy(),
                                "label": label,
                                "confidence": confidence,
                                "raw": raw,
                            }

                        except Exception:
                            result = {
                                "name": file.name,
                                "size": f"{file.size / 1024:.0f} KB",
                                "image": image.copy(),
                                "label": "FAILED",
                                "confidence": 0,
                                "raw": None,
                            }

                        results.append(result)
                        progress.progress((i + 1) / len(uploaded_files))

                    st.session_state.batch_results = results
                    st.session_state.page = "results"
                    st.rerun()

            else:
                camera_col, empty_col = st.columns([1, 1])

                with camera_col:
                    if st.button(
                        "◎ Use Camera",
                        use_container_width=True,
                    ):
                        st.session_state.page = "camera"
                        st.rerun()

    with right:
        render_example_card()

    st.markdown("</div>", unsafe_allow_html=True)


# =========================================
# ANALYZING PAGE
# =========================================

elif st.session_state.page == "analyzing":

    st.markdown(
        """
        <div class="simple-page">
            <h1>Analyzing your cards...</h1>
            <p>Running the ResNet50 classifier.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info("Please wait while your cards are being processed.")


# =========================================
# RESULTS PAGE
# =========================================

elif st.session_state.page == "results":

    results = st.session_state.batch_results

    real_count = sum(x["label"] == "REAL" for x in results)
    fake_count = sum(x["label"] == "FAKE" for x in results)
    failed_count = sum(x["label"] == "FAILED" for x in results)

    st.markdown('<div class="results-wrapper">', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="results-header">
            <div class="results-heading">
                <span class="results-heading-icon">▱</span>
                <div>
                    <h2>Batch results</h2>
                    <p>
                        {len(results)} analyzed ·
                        {real_count} Authentic ·
                        {fake_count} Fake ·
                        {failed_count} failed
                    </p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    result_cols = st.columns(2, gap="medium")

    for i, item in enumerate(results):

        with result_cols[i % 2]:

            with st.container(border=True):

                image_col = st.columns([1])[0]

                with image_col:
                    st.image(
                        item["image"],
                        use_container_width=False,
                        width=150,
                    )

                render_result_card(item)

    st.markdown("<div class='results-bottom'></div>", unsafe_allow_html=True)

    b1, b2 = st.columns(2)

    with b1:
        if st.button(
            "⌂ Back to Home",
            use_container_width=True,
        ):
            st.session_state.page = "home"
            st.session_state.batch_results = []
            st.session_state.batch_fingerprint = None
            st.session_state.upload_key += 1
            st.rerun()

    with b2:
        if st.button(
            "＋ Upload New File",
            type="primary",
            use_container_width=True,
        ):
            st.session_state.page = "home"
            st.session_state.batch_results = []
            st.session_state.batch_fingerprint = None
            st.session_state.upload_key += 1
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# =========================================
# CAMERA PAGE
# =========================================

elif st.session_state.page == "camera":

    st.markdown(
        """
        <div class="camera-page">
            <div class="camera-back-label">
                Capture your card
            </div>
            <h1 class="camera-title">Capture your card</h1>
            <p class="camera-description">
                Lay the card flat, fill the frame and avoid glare
                for the best result.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("← Back to upload"):
        st.session_state.page = "home"
        st.session_state.camera_image = None
        st.session_state.camera_result = None
        st.session_state.camera_data_seen = None
        st.session_state.camera_key += 1
        st.rerun()

    with st.container(border=True):

        captured_data = camera_component(
            key=f"pokescanner_camera_{st.session_state.camera_key}",
        )

        if (
            captured_data
            and captured_data != st.session_state.camera_data_seen
            and isinstance(captured_data, str)
            and captured_data.startswith("data:image")
        ):
            encoded = captured_data.split(",", 1)[1]
            image_bytes = base64.b64decode(encoded)

            st.session_state.camera_image = Image.open(
                BytesIO(image_bytes)
            ).convert("RGB")

            st.session_state.camera_data_seen = captured_data
            st.session_state.camera_result = None

        if st.session_state.camera_image is not None:

            st.image(
                st.session_state.camera_image,
                use_container_width=True,
            )

            c1, c2 = st.columns(2)

            with c1:
                if st.button(
                    "Analyze Captured Card",
                    type="primary",
                    use_container_width=True,
                ):
                    try:
                        label, confidence, raw = predict_card(
                            st.session_state.camera_image,
                            model,
                        )

                        st.session_state.camera_result = {
                            "label": label,
                            "confidence": confidence,
                            "raw": raw,
                        }

                    except Exception:
                        st.session_state.camera_result = {
                            "label": "FAILED",
                            "confidence": 0,
                            "raw": None,
                        }

                    st.rerun()

            with c2:
                if st.button(
                    "Clear Capture",
                    use_container_width=True,
                ):
                    st.session_state.camera_image = None
                    st.session_state.camera_result = None
                    st.session_state.camera_data_seen = None
                    st.session_state.camera_key += 1
                    st.rerun()

            if st.session_state.camera_result:
                result = st.session_state.camera_result

                if result["label"] == "REAL":
                    st.success(
                        f"Authentic Card · {result['confidence']:.1f}%"
                    )
                elif result["label"] == "FAKE":
                    st.error(
                        f"Fake Card · {result['confidence']:.1f}%"
                    )
                else:
                    st.error(
                        "Could not analyze — please check your connection and try again."
                    )


# =========================================
# FOOTER
# =========================================

render_footer()