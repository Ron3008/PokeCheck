import io
import os
import numpy as np
from PIL import Image
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import tensorflow as tf #type:ignore
from tensorflow.keras.applications.resnet50 import preprocess_input

app = FastAPI(title="PokéCheck ResNet50 API")

# Izinkan request dari Vercel / localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = os.getenv("MODEL_PATH", "pokemon_model.keras")
model = tf.keras.models.load_model(MODEL_PATH)

def prepare_image(image_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((224, 224))
    img_array = np.array(img, dtype=np.float32)
    # Catatan: Jika saat training di Emergent pakai rescale 1./255 dan BUKAN preprocess_input,
    # ganti baris di bawah menjadi: img_array = img_array / 255.0
    img_array = preprocess_input(img_array)
    return img_array

@app.get("/")
def health_check():
    return {"status": "ok", "model_loaded": MODEL_PATH}

@app.post("/predict")
async def predict(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="Tidak ada file gambar yang dikirim.")

    batch_images = []
    filenames = []

    for file in files:
        try:
            contents = await file.read()
            processed = prepare_image(contents)
            batch_images.append(processed)
            filenames.append(file.filename or "unknown.jpg")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Gagal memproses {file.filename}: {str(e)}")

    batch_tensor = np.stack(batch_images, axis=0)
    predictions = model.predict(batch_tensor, verbose=0)

    results = []
    for filename, pred in zip(filenames, predictions):
        prob_real = float(pred[0])
        if prob_real >= 0.5:
            label = "REAL"
            confidence = prob_real * 100
        else:
            label = "FAKE"
            confidence = (1.0 - prob_real) * 100

        results.append({
            "filename": filename,
            "label": label,
            "confidence": round(confidence, 2),
            "raw_score": round(prob_real, 4),
        })

    return {"results": results}