# core/model_loader.py
import os
import joblib
import gdown

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
MODEL_URL  = "https://drive.google.com/uc?id=1tLgDcskXXGJb6D02gyOZmIfb3uOHoRi5"

model = None


def load_model():
    global model

    if model is not None:
        return model

    if not os.path.exists(MODEL_PATH):
        print("Downloading model from Google Drive...")
        gdown.download(MODEL_URL, MODEL_PATH, quiet=False)

    print("Loading model...")
    model = joblib.load(MODEL_PATH)
    print("Model loaded successfully")
    return model